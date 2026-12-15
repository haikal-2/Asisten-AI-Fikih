import {
  AnswerMetadata,
  ChatSessionDetail,
  ChatSessionSummary,
  CitationItem,
  GroundingTier,
  HITLRecord,
  QueryAnalysis,
  SourceFilter,
} from '../types';

const API_BASE = (import.meta.env.VITE_API_BASE_URL || '').replace(/\/$/, '');
const LOCAL_STORE_KEY = 'fikih_ai_local_sessions_v1';

function readLocalStore(): Record<string, ChatSessionDetail> {
  if (typeof window === 'undefined') return {};
  try {
    const raw = localStorage.getItem(LOCAL_STORE_KEY);
    return raw ? (JSON.parse(raw) as Record<string, ChatSessionDetail>) : {};
  } catch {
    return {};
  }
}

function writeLocalStore(store: Record<string, ChatSessionDetail>): void {
  if (typeof window === 'undefined') return;
  try {
    localStorage.setItem(LOCAL_STORE_KEY, JSON.stringify(store));
  } catch {
    // Ignore storage quota errors
  }
}

export function saveLocalSessionSnapshot(detail: ChatSessionDetail): void {
  if (!detail.id) return;
  const store = readLocalStore();
  store[detail.id] = detail;
  writeLocalStore(store);
}

export async function listSessions(params?: { q?: string; pinnedOnly?: boolean }): Promise<ChatSessionSummary[]> {
  const qs = new URLSearchParams();
  if (params?.q?.trim()) qs.set('q', params.q.trim());
  if (params?.pinnedOnly) qs.set('pinned_only', 'true');
  const suffix = qs.toString() ? `?${qs.toString()}` : '';

  let serverItems: ChatSessionSummary[] = [];
  try {
    const res = await fetch(`${API_BASE}/api/v2/sessions${suffix}`);
    if (res.ok) serverItems = await res.json();
  } catch {
    // Offline or serverless cold start; fall back to local mirror
  }

  const localStore = readLocalStore();
  const byId = new Map<string, ChatSessionSummary>();
  for (const item of serverItems) byId.set(item.id, item);

  const qLower = (params?.q || '').trim().toLowerCase();
  for (const detail of Object.values(localStore)) {
    if (params?.pinnedOnly && !detail.is_pinned) continue;
    if (qLower) {
      const hay = `${detail.title} ${detail.messages.map((m) => m.content).join(' ')}`.toLowerCase();
      if (!hay.includes(qLower)) continue;
    }
    if (!byId.has(detail.id)) {
      byId.set(detail.id, {
        id: detail.id,
        title: detail.title,
        is_pinned: detail.is_pinned,
        seed: detail.seed ?? null,
        created_at: detail.created_at,
        updated_at: detail.updated_at,
        message_count: detail.messages.length,
      });
    }
  }

  return Array.from(byId.values()).sort((a, b) => {
    if (a.is_pinned !== b.is_pinned) return a.is_pinned ? -1 : 1;
    return b.updated_at.localeCompare(a.updated_at);
  });
}

export async function getSession(sessionId: string): Promise<ChatSessionDetail> {
  try {
    const res = await fetch(`${API_BASE}/api/v2/sessions/${encodeURIComponent(sessionId)}`);
    if (res.ok) {
      const detail = (await res.json()) as ChatSessionDetail;
      saveLocalSessionSnapshot(detail);
      return detail;
    }
  } catch {
    // Fall through to local mirror
  }
  const local = readLocalStore()[sessionId];
  if (local) return local;
  throw new Error('Sesi percakapan tidak ditemukan');
}

export async function updateSession(
  sessionId: string,
  patch: { title?: string; is_pinned?: boolean; seed?: number | null },
): Promise<ChatSessionSummary> {
  const store = readLocalStore();
  if (store[sessionId]) {
    if (patch.title !== undefined) store[sessionId].title = patch.title;
    if (patch.is_pinned !== undefined) store[sessionId].is_pinned = patch.is_pinned;
    if (patch.seed !== undefined) store[sessionId].seed = patch.seed;
    store[sessionId].updated_at = new Date().toISOString();
    writeLocalStore(store);
  }

  try {
    const res = await fetch(`${API_BASE}/api/v2/sessions/${encodeURIComponent(sessionId)}`, {
      method: 'PATCH',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(patch),
    });
    if (res.ok) return res.json();
  } catch {
    // Keep local update if serverless container recycled
  }

  const local = store[sessionId];
  if (local) {
    return {
      id: local.id,
      title: local.title,
      is_pinned: local.is_pinned,
      seed: local.seed ?? null,
      created_at: local.created_at,
      updated_at: local.updated_at,
      message_count: local.messages.length,
    };
  }
  throw new Error('Gagal memperbarui sesi');
}

export async function deleteSession(sessionId: string): Promise<void> {
  const store = readLocalStore();
  if (store[sessionId]) {
    delete store[sessionId];
    writeLocalStore(store);
  }
  try {
    await fetch(`${API_BASE}/api/v2/sessions/${encodeURIComponent(sessionId)}`, {
      method: 'DELETE',
    });
  } catch {
    // Local deletion already succeeded
  }
}

export interface StreamCallbacks {
  onStatus?: (stage: string, text: string) => void;
  onCitations?: (payload: {
    session_id: string;
    citations: CitationItem[];
    grounding_tier: GroundingTier;
    query_analysis: QueryAnalysis;
  }) => void;
  onToken?: (delta: string) => void;
  onMetadata?: (metadata: AnswerMetadata) => void;
  onFollowups?: (suggestions: string[]) => void;
  onDone?: (payload: {
    message_id: string;
    session_id: string;
    title: string;
    grounding_tier: GroundingTier;
  }) => void;
  onError?: (message: string) => void;
}

export async function streamChat(
  body: {
    session_id?: string | null;
    message: string;
    source_filter: SourceFilter;
    seed?: number | null;
    regenerate?: boolean;
    history?: Array<{ role: string; content: string }>;
  },
  callbacks: StreamCallbacks,
  signal?: AbortSignal,
): Promise<void> {
  const res = await fetch(`${API_BASE}/api/v2/chat/stream`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
    signal,
  });

  if (!res.ok || !res.body) {
    const errText = await res.text().catch(() => 'Gagal menghubungi server');
    throw new Error(errText || `HTTP ${res.status}`);
  }

  const reader = res.body.getReader();
  const decoder = new TextDecoder('utf-8');
  let buffer = '';

  const dispatchBlock = (block: string) => {
    let eventName = 'message';
    const dataLines: string[] = [];
    for (const rawLine of block.split(/\r?\n/)) {
      if (rawLine.startsWith('event:')) {
        eventName = rawLine.slice(6).trim();
      } else if (rawLine.startsWith('data:')) {
        dataLines.push(rawLine.slice(5).trim());
      }
    }
    if (dataLines.length === 0) return;
    try {
      const payload = JSON.parse(dataLines.join('\n'));
      switch (eventName) {
        case 'status':
          callbacks.onStatus?.(payload.stage, payload.text);
          break;
        case 'citations':
          callbacks.onCitations?.(payload);
          break;
        case 'token':
          callbacks.onToken?.(payload.delta || '');
          break;
        case 'metadata':
          callbacks.onMetadata?.(payload.metadata || {});
          break;
        case 'followups':
          callbacks.onFollowups?.(payload.suggestions || []);
          break;
        case 'done':
          callbacks.onDone?.(payload);
          break;
        case 'error':
          callbacks.onError?.(payload.message || 'Terjadi kesalahan saat menghasilkan jawaban.');
          break;
      }
    } catch {
      // Ignore malformed trailing fragments
    }
  };

  while (true) {
    const { value, done } = await reader.read();
    if (done) break;
    buffer += decoder.decode(value, { stream: true });
    const parts = buffer.split(/\r?\n\r?\n/);
    buffer = parts.pop() || '';
    for (const part of parts) {
      if (part.trim()) dispatchBlock(part);
    }
  }

  if (buffer.trim()) {
    dispatchBlock(buffer);
  }
}

export async function fetchHitlQueue(status?: string): Promise<HITLRecord[]> {
  const qs = status && status !== 'semua' ? `?status=${encodeURIComponent(status)}` : '';
  const res = await fetch(`${API_BASE}/api/v1/hitl/queue${qs}`);
  if (!res.ok) throw new Error('Gagal memuat antrean HITL');
  return res.json();
}

export async function verifyHitlRecord(payload: {
  interaction_id: string;
  reviewer_name: string;
  decision: 'verified' | 'flagged';
  notes: string;
}): Promise<HITLRecord> {
  const res = await fetch(`${API_BASE}/api/v1/hitl/verify`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  });
  if (!res.ok) throw new Error('Gagal menyimpan verifikasi HITL');
  return res.json();
}

export async function submitDalilReport(payload: {
  session_id?: string | null;
  message_id?: string | null;
  reason: string;
  details?: string;
}): Promise<void> {
  const res = await fetch(`${API_BASE}/api/v2/feedback`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  });
  if (!res.ok) throw new Error('Gagal mengirim laporan kekeliruan dalil');
}

export function safeExternalUrl(url: string): string | null {
  try {
    const parsed = new URL(url);
    if (parsed.protocol === 'https:' || parsed.protocol === 'http:') {
      return parsed.toString();
    }
    return null;
  } catch {
    return null;
  }
}
