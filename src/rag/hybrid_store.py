"""
Hybrid Vector Store untuk Asisten AI Fikih Terbimbing.

Arsitektur Pilihan: ChromaDB (Persistent Embedded Vector DB) + BM25Okapi + Reciprocal Rank Fusion (RRF).
Alasan memilih ChromaDB dibandingkan Qdrant untuk proyek akademik ini:
1. Berjalan lokal (embedded SQLite + HNSW) tanpa memerlukan server Docker terpisah.
2. Mendukung metadata filtering native (source_type, topic_category, verification_status).
3. Mudah direplikasi oleh seluruh 4 anggota tim dan dosen penguji lewat satu perintah pip.

Fallback otomatis: Jika chromadb / sentence-transformers belum terpasang (misal lingkungan CI ringan),
kelas ini secara otomatis menggunakan TF-IDF dense cosine (NumPy) + BM25Okapi bawaan agar sistem
tetap berjalan 100% fungsional tanpa runtime error.
"""
import json
import math
import re
from collections import Counter
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import numpy as np

from src.config import CHROMA_PERSIST_DIR, EMBEDDING_MODEL, PROCESSED_CORPUS_PATH, VECTOR_BACKEND
from src.schemas import CorpusChunk


STOPWORDS_ID = {
    "yang", "dan", "di", "ke", "dari", "pada", "dalam", "untuk", "dengan", "atau",
    "adalah", "itu", "ini", "sebagai", "oleh", "atas", "bagi", "jika", "apabila",
    "bagaimana", "apa", "apakah", "menurut", "hukum", "tentang", "secara", "dapat",
    "harus", "wajib", "ada", "tidak", "bukan", "telah", "akan", "para", "tersebut", "tahun", "hari", "bulan", "berapa", "siapa", "dimana", "kapan", "ini", "terbaru",
}


TRANSLITERATION_MAP = {
    "sholat": "shalat",
    "salat": "shalat",
    "wudu": "wudhu",
    "khinzir": "babi",
    "kripto": "cryptocurrency",
    "qorib": "qarib",
    "ramadan": "ramadhan",
    "qurban": "kurban",
    "tayammum": "tayamum",
    "thoharoh": "thaharah",
    "mugholadzoh": "mughallazhah",
    "mughaladzah": "mughallazhah",
    "mukhofafah": "mukhaffafah",
    "mutawasitoh": "mutawassithah",
}


def tokenize(text: str) -> List[str]:
    tokens = re.findall(r"[a-zA-Z0-9']+", text.lower())
    out: List[str] = []
    for t in tokens:
        if len(t) <= 1 or t in STOPWORDS_ID:
            continue
        out.append(TRANSLITERATION_MAP.get(t, t))
    return out


class SimpleBM25:
    """Implementasi BM25Okapi ringan (kompatibel jika rank_bm25 tidak terpasang)."""

    def __init__(self, tokenized_docs: List[List[str]], k1: float = 1.5, b: float = 0.75):
        self.k1 = k1
        self.b = b
        self.doc_freqs: List[Counter] = [Counter(doc) for doc in tokenized_docs]
        self.doc_lens = [len(doc) for doc in tokenized_docs]
        self.avgdl = sum(self.doc_lens) / max(len(self.doc_lens), 1)
        self.N = len(tokenized_docs)
        df: Counter = Counter()
        for doc in tokenized_docs:
            for w in set(doc):
                df[w] += 1
        self.idf = {
            w: math.log((self.N - freq + 0.5) / (freq + 0.5) + 1.0)
            for w, freq in df.items()
        }

    def get_scores(self, query_tokens: List[str]) -> np.ndarray:
        scores = np.zeros(self.N, dtype=np.float64)
        for i, freqs in enumerate(self.doc_freqs):
            dl = self.doc_lens[i]
            s = 0.0
            for q in query_tokens:
                if q in freqs:
                    tf = freqs[q]
                    idf = self.idf.get(q, 0.0)
                    denom = tf + self.k1 * (1 - self.b + self.b * dl / max(self.avgdl, 1.0))
                    s += idf * (tf * (self.k1 + 1)) / max(denom, 1e-9)
            scores[i] = s
        return scores


class HybridVectorStore:
    def __init__(self, corpus_path: Path = PROCESSED_CORPUS_PATH):
        self.corpus_path = corpus_path
        self.chunks: List[CorpusChunk] = []
        self.chunk_map: Dict[str, CorpusChunk] = {}
        self.backend_used: str = "numpy_hybrid"
        self._bm25 = None
        self._chroma_collection = None
        self._embedder = None
        self._tfidf_matrix: Optional[np.ndarray] = None
        self._vocab: Dict[str, int] = {}
        self._idf_vec: Optional[np.ndarray] = None
        self.load_and_index()

    def load_and_index(self) -> None:
        with open(self.corpus_path, "r", encoding="utf-8") as f:
            raw = json.load(f)
        self.chunks = [CorpusChunk(**item) for item in raw]
        self.chunk_map = {c.chunk_id: c for c in self.chunks}

        # 1. Build BM25 sparse index (always active)
        tokenized_docs = [
            tokenize(f"{c.title} {c.reference_number} {c.topic_category} {c.content_text}")
            for c in self.chunks
        ]
        try:
            from rank_bm25 import BM25Okapi  # type: ignore
            self._bm25 = BM25Okapi(tokenized_docs)
        except ImportError:
            self._bm25 = SimpleBM25(tokenized_docs)

        # 2. Build Dense Vector Index (ChromaDB + Multilingual-E5 if available, else NumPy TF-IDF)
        use_chroma = VECTOR_BACKEND in ("auto", "chroma")
        if use_chroma:
            try:
                import chromadb  # type: ignore
                from sentence_transformers import SentenceTransformer  # type: ignore

                CHROMA_PERSIST_DIR.mkdir(parents=True, exist_ok=True)
                client = chromadb.PersistentClient(path=str(CHROMA_PERSIST_DIR))
                self._chroma_collection = client.get_or_create_collection(
                    name="korpus_fikih_kelompok10",
                    metadata={"hnsw:space": "cosine"},
                )
                self._embedder = SentenceTransformer(EMBEDDING_MODEL)
                if self._chroma_collection.count() != len(self.chunks):
                    existing = self._chroma_collection.get()
                    if existing and existing.get("ids"):
                        self._chroma_collection.delete(ids=existing["ids"])
                    passages = [f"passage: {c.title}. {c.content_text}" for c in self.chunks]
                    embs = self._embedder.encode(passages, normalize_embeddings=True).tolist()
                    self._chroma_collection.add(
                        ids=[c.chunk_id for c in self.chunks],
                        embeddings=embs,
                        documents=[c.content_text for c in self.chunks],
                        metadatas=[
                            {
                                "source_type": c.source_type,
                                "topic_category": c.topic_category,
                                "verification_status": c.verification_status,
                            }
                            for c in self.chunks
                        ],
                    )
                self.backend_used = "chromadb_multilingual_e5_bm25"
                return
            except Exception:
                self._chroma_collection = None
                self._embedder = None

        # Fallback: NumPy TF-IDF Cosine + BM25 Hybrid
        self._build_numpy_dense_index(tokenized_docs)
        self.backend_used = "numpy_tfidf_bm25"

    def _build_numpy_dense_index(self, tokenized_docs: List[List[str]]) -> None:
        vocab_set = sorted({tok for doc in tokenized_docs for tok in doc})
        self._vocab = {w: idx for idx, w in enumerate(vocab_set)}
        n_docs = len(tokenized_docs)
        n_terms = len(vocab_set)
        df = np.zeros(n_terms, dtype=np.float64)
        tf_mat = np.zeros((n_docs, n_terms), dtype=np.float64)

        for i, doc in enumerate(tokenized_docs):
            counts = Counter(doc)
            for w, cnt in counts.items():
                j = self._vocab[w]
                tf_mat[i, j] = 1.0 + math.log(cnt)
                df[j] += 1.0

        self._idf_vec = np.log((n_docs + 1.0) / (df + 1.0)) + 1.0
        tfidf = tf_mat * self._idf_vec
        norms = np.linalg.norm(tfidf, axis=1, keepdims=True)
        norms[norms == 0] = 1.0
        self._tfidf_matrix = tfidf / norms

    def _dense_scores(self, query: str) -> Dict[str, float]:
        if self._chroma_collection is not None and self._embedder is not None:
            q_emb = self._embedder.encode([f"query: {query}"], normalize_embeddings=True).tolist()
            res = self._chroma_collection.query(query_embeddings=q_emb, n_results=len(self.chunks))
            ids = res["ids"][0]
            dists = res["distances"][0]
            return {cid: max(0.0, 1.0 - float(d)) for cid, d in zip(ids, dists)}

        # NumPy TF-IDF cosine similarity
        assert self._tfidf_matrix is not None and self._idf_vec is not None
        q_tokens = tokenize(query)
        q_vec = np.zeros(len(self._vocab), dtype=np.float64)
        counts = Counter(q_tokens)
        for w, cnt in counts.items():
            if w in self._vocab:
                q_vec[self._vocab[w]] = (1.0 + math.log(cnt)) * self._idf_vec[self._vocab[w]]
        norm = np.linalg.norm(q_vec)
        if norm == 0:
            return {c.chunk_id: 0.0 for c in self.chunks}
        q_vec = q_vec / norm
        sims = self._tfidf_matrix @ q_vec
        return {self.chunks[i].chunk_id: float(sims[i]) for i in range(len(self.chunks))}

    def search(
        self,
        query: str,
        top_k: int = 4,
        topic_filter: Optional[str] = None,
        source_filter: Optional[str] = None,
        expanded_query: Optional[str] = None,
        prefer_multi_source: bool = False,
    ) -> List[Tuple[CorpusChunk, float]]:
        """Hybrid search (Dense + BM25) with optional expansion and cross-source balancing."""
        q_tokens = tokenize(query)
        exp_text = (expanded_query or "").strip()
        use_expansion = bool(exp_text and exp_text.lower() != query.strip().lower())
        exp_tokens = tokenize(exp_text) if use_expansion else []

        if not q_tokens and not exp_tokens:
            return []

        dense_orig = self._dense_scores(query)
        dense_exp = self._dense_scores(exp_text) if use_expansion else {}
        bm25_orig = self._bm25.get_scores(q_tokens) if q_tokens else np.zeros(len(self.chunks))
        bm25_exp = self._bm25.get_scores(exp_tokens) if use_expansion and exp_tokens else None

        # Corpus-size-adaptive BM25 saturation (IDF scales with log(N)).
        bm25_scale = max(10.0, 3.5 * math.log(max(len(self.chunks), 10)))
        is_e5_chroma = self._chroma_collection is not None and self._embedder is not None

        norm_topic = topic_filter.lower().strip() if topic_filter else ""
        norm_source = source_filter.lower().strip() if source_filter else ""

        scored: List[Tuple[CorpusChunk, float]] = []
        for idx, chunk in enumerate(self.chunks):
            if norm_topic and norm_topic != "semua":
                if chunk.topic_category.lower() != norm_topic:
                    continue
            if norm_source and norm_source != "semua":
                if chunk.source_type.lower() != norm_source:
                    continue

            d_o = dense_orig.get(chunk.chunk_id, 0.0)
            d_raw = max(d_o, 0.94 * dense_exp.get(chunk.chunk_id, 0.0)) if use_expansion else d_o

            b_o = float(bm25_orig[idx])
            if bm25_exp is not None:
                # Dampen expanded BM25 because expanded queries carry more tokens.
                b_raw = max(b_o, 0.55 * float(bm25_exp[idx]))
            else:
                b_raw = b_o

            if is_e5_chroma:
                # Rescale Multilingual-E5 anisotropic cosine baseline ([0.80, 0.95] -> [0.0, 1.0]).
                d_cal = max(0.0, min(1.0, (d_raw - 0.80) / 0.15))
                b_cal = min(1.0, b_raw / bm25_scale)
                hybrid_score = (0.60 * d_cal) + (0.40 * b_cal)
            else:
                b_cal = min(1.0, b_raw / bm25_scale)
                if d_raw < 0.08 and b_raw < 3.0:
                    hybrid_score = 0.0
                else:
                    hybrid_score = (0.60 * d_raw) + (0.40 * b_cal)
            scored.append((chunk, round(hybrid_score, 4)))

        scored.sort(key=lambda x: x[1], reverse=True)
        if not scored:
            return []

        if prefer_multi_source and (not norm_source or norm_source == "semua") and top_k > 1:
            return self._select_multi_source(scored, top_k=top_k)
        return scored[:top_k]

    @staticmethod
    def _select_multi_source(
        scored: List[Tuple[CorpusChunk, float]],
        top_k: int,
    ) -> List[Tuple[CorpusChunk, float]]:
        """Keep the highest-scoring chunk first, then surface strong complementary source types."""
        pool = scored[: max(top_k * 3, 12)]
        top_score = pool[0][1]
        if top_score <= 0:
            return pool[:top_k]

        min_diverse_score = max(0.45, top_score * 0.70)
        selected: List[Tuple[CorpusChunk, float]] = [pool[0]]
        used_ids = {pool[0][0].chunk_id}
        seen_sources = {pool[0][0].source_type}

        # Pass 1: pick the strongest candidate from each unseen source_type above relevance floor.
        for chunk, score in pool[1:]:
            if len(selected) >= top_k:
                break
            if score < min_diverse_score:
                continue
            if chunk.source_type not in seen_sources and chunk.chunk_id not in used_ids:
                selected.append((chunk, score))
                used_ids.add(chunk.chunk_id)
                seen_sources.add(chunk.source_type)

        # Pass 2: fill remaining slots strictly by hybrid score.
        for chunk, score in pool[1:]:
            if len(selected) >= top_k:
                break
            if chunk.chunk_id not in used_ids:
                selected.append((chunk, score))
                used_ids.add(chunk.chunk_id)

        return selected

    def search_multi_query(
        self,
        queries: List[str],
        top_k: int = 6,
        source_filter: Optional[str] = None,
        prefer_multi_source: bool = True,
        rrf_k: int = 60,
    ) -> List[Tuple[CorpusChunk, float, float]]:
        """
        Multi-Query Hybrid Retrieval with Reciprocal Rank Fusion (ChromaDB E5 + BM25Okapi)
        and cross-source diversity balancing. Returns list of (chunk, display_score, best_raw_cosine).
        """
        clean_queries = [q.strip() for q in queries if q and q.strip()][:5]
        if not clean_queries:
            return []

        norm_source = source_filter.lower().strip() if source_filter else ""
        eligible_indices = [
            i
            for i, c in enumerate(self.chunks)
            if not norm_source or norm_source == "semua" or c.source_type.lower() == norm_source
        ]
        if not eligible_indices:
            return []

        rrf_scores: Dict[int, float] = {i: 0.0 for i in eligible_indices}
        best_cosine: Dict[int, float] = {i: 0.0 for i in eligible_indices}
        best_bm25: Dict[int, float] = {i: 0.0 for i in eligible_indices}

        for q_idx, q in enumerate(clean_queries):
            q_weight = 1.25 if q_idx == 0 else 1.0
            dense_map = self._dense_scores(q)
            q_tokens = tokenize(q)
            bm25_arr = self._bm25.get_scores(q_tokens) if q_tokens else np.zeros(len(self.chunks))

            dense_ranked = sorted(
                eligible_indices,
                key=lambda i: dense_map.get(self.chunks[i].chunk_id, 0.0),
                reverse=True,
            )
            bm25_ranked = sorted(
                eligible_indices,
                key=lambda i: float(bm25_arr[i]),
                reverse=True,
            )

            for rank, idx in enumerate(dense_ranked[:40], start=1):
                d_val = dense_map.get(self.chunks[idx].chunk_id, 0.0)
                if d_val > best_cosine[idx]:
                    best_cosine[idx] = d_val
                rrf_scores[idx] += q_weight * (0.60 / (rrf_k + rank))

            for rank, idx in enumerate(bm25_ranked[:40], start=1):
                b_val = float(bm25_arr[idx])
                if b_val > best_bm25[idx]:
                    best_bm25[idx] = b_val
                if b_val > 0.0:
                    rrf_scores[idx] += q_weight * (0.40 / (rrf_k + rank))

        ranked_indices = sorted(eligible_indices, key=lambda i: rrf_scores[i], reverse=True)
        max_rrf = rrf_scores[ranked_indices[0]] if ranked_indices else 1e-9
        is_e5_chroma = self._chroma_collection is not None and self._embedder is not None

        pool: List[Tuple[CorpusChunk, float, float]] = []
        for idx in ranked_indices[: max(top_k * 3, 15)]:
            raw_cos = best_cosine[idx]
            if is_e5_chroma:
                d_cal = max(0.0, min(1.0, (raw_cos - 0.80) / 0.15))
            else:
                d_cal = raw_cos
            rrf_norm = rrf_scores[idx] / max(max_rrf, 1e-9)
            combined = round(min(1.0, (0.55 * d_cal) + (0.45 * rrf_norm)), 4)
            pool.append((self.chunks[idx], combined, round(raw_cos, 4)))

        if not pool:
            return []

        if not prefer_multi_source or (norm_source and norm_source != "semua") or top_k <= 1:
            return pool[:top_k]

        # Cross-source diversity balancing: lock #1, then promote strong distinct source types.
        selected: List[Tuple[CorpusChunk, float, float]] = [pool[0]]
        used_ids = {pool[0][0].chunk_id}
        seen_sources = {pool[0][0].source_type}
        top_combined = pool[0][1]

        for item in pool[1:]:
            if len(selected) >= top_k:
                break
            chunk, comb, _ = item
            if comb < max(0.32, top_combined * 0.62):
                continue
            if chunk.source_type not in seen_sources and chunk.chunk_id not in used_ids:
                selected.append(item)
                used_ids.add(chunk.chunk_id)
                seen_sources.add(chunk.source_type)

        for item in pool[1:]:
            if len(selected) >= top_k:
                break
            if item[0].chunk_id not in used_ids:
                selected.append(item)
                used_ids.add(item[0].chunk_id)

        return selected

    def stats(self) -> Dict:
        by_source: Dict[str, int] = {}
        by_topic: Dict[str, int] = {}
        for c in self.chunks:
            by_source[c.source_type] = by_source.get(c.source_type, 0) + 1
            by_topic[c.topic_category] = by_topic.get(c.topic_category, 0) + 1
        return {
            "total_chunks": len(self.chunks),
            "backend": self.backend_used,
            "by_source_type": by_source,
            "by_topic_category": by_topic,
        }
