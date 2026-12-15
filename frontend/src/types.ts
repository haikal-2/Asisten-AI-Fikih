export type SourceFilter = 'semua' | 'fatwa_mui' | 'dsn_mui' | 'kitab_kuning' | 'tafsir';

export type GroundingTier = 'tier1_corpus' | 'tier2_hybrid_fiqh' | 'tier3_fallback' | 'greeting';

export interface CitationItem {
  chunk_id: string;
  source_type: string;
  title: string;
  reference_number: string;
  author_or_issuer: string;
  year: number;
  topic_category: string;
  source_url: string;
  excerpt: string;
  score: number;
}

export interface KhulashahData {
  status_hukum: string;
  rujukan_utama: string;
  ringkasan: string;
}

export interface ArabicSourceItem {
  source_type: string;
  reference: string;
  arabic_text: string;
  translation: string;
  metadata_detail?: string;
  grade?: string | null;
}

export interface MazhabOpinion {
  mazhab: string;
  ringkasan: string;
  dalil: string;
}

export interface AnswerMetadata {
  khulashah?: KhulashahData | null;
  arabic_sources?: ArabicSourceItem[];
  mazhab_comparison?: MazhabOpinion[];
  citation_highlights?: Record<string, string>;
}

export interface QueryAnalysis {
  is_islamic_or_fiqh_related: boolean;
  standalone_question: string;
  suggested_title?: string | null;
  intent_type: string;
  detected_topic: string;
  explicit_source_requested?: string | null;
  expanded_search_queries: string[];
  fiqh_keywords_arabic_id: string[];
}

export interface ChatMessage {
  id: string;
  session_id: string;
  role: 'user' | 'assistant';
  content: string;
  citations: CitationItem[];
  query_analysis?: QueryAnalysis | Record<string, unknown>;
  metadata?: AnswerMetadata;
  grounding_tier?: GroundingTier;
  created_at: string;
  isStreaming?: boolean;
  statusText?: string;
  followups?: string[];
}

export interface ChatSessionSummary {
  id: string;
  title: string;
  created_at: string;
  updated_at: string;
  is_pinned: boolean;
  seed?: number | null;
  message_count: number;
}

export interface ChatSessionDetail extends ChatSessionSummary {
  messages: ChatMessage[];
}

export interface HITLRecord {
  interaction_id: string;
  timestamp: string;
  question: string;
  answer: string;
  is_fallback: boolean;
  confidence_score: number;
  verification_status: 'verified' | 'pending_hitl' | 'flagged';
  reviewer_name?: string | null;
  reviewer_notes?: string;
  citations: CitationItem[];
}
