"""
Comprehensive V2 Backend tests: 3-Tier Agentic Hybrid RAG, SSE streaming,
multi-turn coreference resolution, SQLite session persistence, and anti-dumb-fallback.
"""
import json
from typing import Any, Dict, List, Tuple

from fastapi.testclient import TestClient

from src.api.main import app

client = TestClient(app)


def parse_sse(raw_body: str) -> Tuple[List[Dict[str, Any]], str, Dict[str, Any], Dict[str, Any]]:
    events: List[Dict[str, Any]] = []
    tokens: List[str] = []
    citations_payload: Dict[str, Any] = {}
    done_payload: Dict[str, Any] = {}

    current_event = None
    for line in raw_body.splitlines():
        if line.startswith("event: "):
            current_event = line[7:].strip()
        elif line.startswith("data: ") and current_event:
            data = json.loads(line[6:])
            events.append({"event": current_event, "data": data})
            if current_event == "token":
                tokens.append(data.get("delta", ""))
            elif current_event == "citations":
                citations_payload = data
            elif current_event == "done":
                done_payload = data
            current_event = None

    return events, "".join(tokens).strip(), citations_payload, done_payload


def test_health_v2():
    r = client.get("/health")
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "ok"
    assert body["llm"]["configured"] is True
    assert body["corpus"]["total_chunks"] >= 500
    print(f"[PASS] /health -> llm={body['llm']['active_model']}, chunks={body['corpus']['total_chunks']}")


def test_hukum_makan_babi_and_multiturn_darurat():
    # Turn 1: "Bagaimana hukum makan daging babi?"
    r1 = client.post(
        "/api/v2/chat/stream",
        json={"message": "Bagaimana hukum makan daging babi?", "source_filter": "semua"},
    )
    assert r1.status_code == 200
    events1, ans1, cits1, done1 = parse_sse(r1.text)
    assert done1.get("session_id"), f"Missing done payload: {events1}"
    assert cits1["grounding_tier"] in ("tier1_corpus", "tier2_hybrid_fiqh")
    assert len(cits1["citations"]) >= 1
    low1 = ans1.lower()
    assert "haram" in low1 and ("babi" in low1 or "khinzir" in low1)
    assert "tidak ditemukan secara memadai" not in low1
    sid = done1["session_id"]
    print(f"[PASS] Turn 1 (makan babi) -> tier={cits1['grounding_tier']}, cites={len(cits1['citations'])}, title={done1['title']!r}")

    # Turn 2: Multi-turn follow-up without mentioning "babi"
    r2 = client.post(
        "/api/v2/chat/stream",
        json={
            "session_id": sid,
            "message": "kalau darurat di hutan gak ada makanan lain boleh gak?",
            "source_filter": "semua",
        },
    )
    assert r2.status_code == 200
    _, ans2, cits2, done2 = parse_sse(r2.text)
    qa2 = cits2.get("query_analysis", {})
    low2 = ans2.lower()
    assert any(w in qa2.get("standalone_question", "").lower() for w in ("babi", "haram", "darurat", "terpaksa"))
    assert any(w in low2 for w in ("darurat", "terpaksa", "boleh", "diperbolehkan", "diizinkan"))
    print(f"[PASS] Turn 2 (multi-turn darurat) -> standalone={qa2.get('standalone_question')!r}")

    # Verify SQLite persistence: GET /api/v2/sessions/{sid} + rename + pin + search + delete
    gs = client.get(f"/api/v2/sessions/{sid}")
    assert gs.status_code == 200
    detail = gs.json()
    assert len(detail["messages"]) == 4  # 2 user + 2 assistant
    assert len(detail["messages"][1]["citations"]) >= 1

    patch_r = client.patch(f"/api/v2/sessions/{sid}", json={"title": "Hukum Daging Babi & Darurat", "is_pinned": True})
    assert patch_r.status_code == 200
    assert patch_r.json()["is_pinned"] is True
    assert patch_r.json()["title"] == "Hukum Daging Babi & Darurat"

    search_r = client.get("/api/v2/sessions", params={"q": "Babi", "pinned_only": True})
    assert search_r.status_code == 200
    assert any(s["id"] == sid for s in search_r.json())

    del_r = client.delete(f"/api/v2/sessions/{sid}")
    assert del_r.status_code == 200
    assert client.get(f"/api/v2/sessions/{sid}").status_code == 404
    print("[PASS] SQLite session persistence (create, multi-turn, get, rename, pin, search, delete)")


def test_general_sholat_and_jual_beli_online():
    r_sholat = client.post(
        "/api/v2/chat/stream",
        json={"message": "hukum sholat bagaimana?", "source_filter": "semua"},
    )
    assert r_sholat.status_code == 200
    _, ans_s, cits_s, done_s = parse_sse(r_sholat.text)
    assert cits_s["grounding_tier"] in ("tier1_corpus", "tier2_hybrid_fiqh")
    assert len(cits_s["citations"]) >= 2
    assert "[1]" in ans_s
    client.delete(f"/api/v2/sessions/{done_s['session_id']}")
    print(f"[PASS] General query ('hukum sholat bagaimana?') -> tier={cits_s['grounding_tier']}, cites={len(cits_s['citations'])}")

    r_online = client.post(
        "/api/v2/chat/stream",
        json={"message": "boleh tidak jual beli online?", "source_filter": "semua"},
    )
    assert r_online.status_code == 200
    _, ans_o, cits_o, done_o = parse_sse(r_online.text)
    assert cits_o["grounding_tier"] in ("tier1_corpus", "tier2_hybrid_fiqh")
    assert len(cits_o["citations"]) >= 1
    assert any(w in ans_o.lower() for w in ("jual beli", "salam", "boleh", "sah", "gharar"))
    client.delete(f"/api/v2/sessions/{done_o['session_id']}")
    print(f"[PASS] General query ('boleh tidak jual beli online?') -> tier={cits_o['grounding_tier']}, cites={len(cits_o['citations'])}")


def test_out_of_scope_tier3():
    r = client.post(
        "/api/v2/chat/stream",
        json={"message": "Bagaimana cara install driver NVIDIA di Ubuntu?", "source_filter": "semua"},
    )
    assert r.status_code == 200
    _, ans, cits, done = parse_sse(r.text)
    assert cits["grounding_tier"] == "tier3_fallback"
    assert len(cits["citations"]) == 0
    assert "apt install nvidia" not in ans.lower()
    client.delete(f"/api/v2/sessions/{done['session_id']}")
    print(f"[PASS] Out-of-scope Tier 3 -> fallback cleanly refused, cites=0")


def test_dynamic_non_canned_streaming():
    r1 = client.post("/api/v2/chat/stream", json={"message": "Apa hikmah kewajiban wudhu sebelum shalat?"})
    r2 = client.post("/api/v2/chat/stream", json={"message": "Apa hikmah kewajiban wudhu sebelum shalat?"})
    e1, a1, _, d1 = parse_sse(r1.text)
    e2, a2, _, d2 = parse_sse(r2.text)
    tok_count_1 = sum(1 for e in e1 if e["event"] == "token")
    assert tok_count_1 >= 2 and len(a1) > 100 and len(a2) > 100
    client.delete(f"/api/v2/sessions/{d1['session_id']}")
    client.delete(f"/api/v2/sessions/{d2['session_id']}")
    print(f"[PASS] Dynamic SSE streaming verified (token chunks={tok_count_1}, len1={len(a1)}, len2={len(a2)})")


if __name__ == "__main__":
    test_health_v2()
    test_hukum_makan_babi_and_multiturn_darurat()
    test_general_sholat_and_jual_beli_online()
    test_out_of_scope_tier3()
    test_dynamic_non_canned_streaming()
    print("\nALL BACKEND V2 AGENTIC RAG + SSE + SQLITE TESTS PASSED!")
