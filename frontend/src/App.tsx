import React, { useCallback, useEffect, useRef, useState } from 'react';
import { AnimatePresence } from 'framer-motion';
import { Analytics } from '@vercel/analytics/react';
import {
  deleteSession,
  getSession,
  listSessions,
  saveLocalSessionSnapshot,
  streamChat,
  updateSession,
} from './api/client';
import { AdminHitlPage } from './components/AdminHitlPage';
import { ChatView } from './components/ChatView';
import { HeroScreen } from './components/HeroScreen';
import { HistoryDrawer } from './components/HistoryDrawer';
import { SettingsModal } from './components/SettingsModal';
import { ActiveDrawer, SlimRail } from './components/SlimRail';
import { TabayyunDrawer } from './components/TabayyunDrawer';
import { ChatMessage, ChatSessionSummary, CitationItem, SourceFilter } from './types';

const LAST_SESSION_KEY = 'fikih_ai_last_session_id';

export const App: React.FC = () => {
  // Hidden route strictly for lecturer/grading HITL demos without polluting end-user UI.
  if (typeof window !== 'undefined' && window.location.pathname === '/admin/hitl') {
    return <AdminHitlPage />;
  }

  const [sessions, setSessions] = useState<ChatSessionSummary[]>([]);
  const [activeSessionId, setActiveSessionId] = useState<string | null>(null);
  const [sessionTitle, setSessionTitle] = useState<string>('Percakapan Baru');
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [input, setInput] = useState('');
  const [sourceFilter, setSourceFilter] = useState<SourceFilter>('semua');
  const [isStreaming, setIsStreaming] = useState(false);

  const [activeDrawer, setActiveDrawer] = useState<ActiveDrawer>('none');
  const [historySearch, setHistorySearch] = useState('');
  const [drawerCitations, setDrawerCitations] = useState<CitationItem[]>([]);
  const [drawerHighlights, setDrawerHighlights] = useState<Record<string, string> | undefined>(undefined);
  const [highlightedCitation, setHighlightedCitation] = useState<number | null>(null);
  const [activeSessionPinned, setActiveSessionPinned] = useState(false);

  const [settingsOpen, setSettingsOpen] = useState(false);
  const [useSeed, setUseSeed] = useState(false);
  const [seedValue, setSeedValue] = useState(42);
  const [errorBanner, setErrorBanner] = useState<string | null>(null);

  const abortRef = useRef<AbortController | null>(null);

  const refreshSessions = useCallback(async (q = '', pinnedOnly = false) => {
    try {
      const data = await listSessions({ q, pinnedOnly });
      setSessions(data);
    } catch {
      // Backend may still be booting
    }
  }, []);

  // Load saved sessions and restore last opened session cleanly after reload.
  useEffect(() => {
    refreshSessions();
    const savedId = localStorage.getItem(LAST_SESSION_KEY);
    if (savedId) {
      getSession(savedId)
        .then((detail) => {
          setActiveSessionId(detail.id);
          setSessionTitle(detail.title);
          setActiveSessionPinned(detail.is_pinned);
          setMessages(detail.messages);
          const lastWithCits = [...detail.messages].reverse().find((m) => m.citations?.length > 0);
          setDrawerCitations(lastWithCits?.citations || []);
          setDrawerHighlights(lastWithCits?.metadata?.citation_highlights);
        })
        .catch(() => {
          localStorage.removeItem(LAST_SESSION_KEY);
        });
    }
  }, [refreshSessions]);

  useEffect(() => {
    if (activeDrawer === 'history' || activeDrawer === 'pinned') {
      refreshSessions(historySearch, activeDrawer === 'pinned');
    }
  }, [activeDrawer, historySearch, refreshSessions]);

  const handleNewChat = () => {
    abortRef.current?.abort();
    setIsStreaming(false);
    setActiveSessionId(null);
    setSessionTitle('Percakapan Baru');
    setActiveSessionPinned(false);
    setMessages([]);
    setDrawerCitations([]);
    setDrawerHighlights(undefined);
    setHighlightedCitation(null);
    setErrorBanner(null);
    localStorage.removeItem(LAST_SESSION_KEY);
    if (activeDrawer === 'tabayyun') setActiveDrawer('none');
  };

  const handleSelectSession = async (sessionId: string) => {
    abortRef.current?.abort();
    setIsStreaming(false);
    setErrorBanner(null);
    try {
      const detail = await getSession(sessionId);
      setActiveSessionId(detail.id);
      setSessionTitle(detail.title);
      setActiveSessionPinned(detail.is_pinned);
      setMessages(detail.messages);
      const lastWithCits = [...detail.messages].reverse().find((m) => m.citations?.length > 0);
      setDrawerCitations(lastWithCits?.citations || []);
      setDrawerHighlights(lastWithCits?.metadata?.citation_highlights);
      setHighlightedCitation(null);
      localStorage.setItem(LAST_SESSION_KEY, detail.id);
      if (window.innerWidth < 768) {
        setActiveDrawer('none');
      }
    } catch (e) {
      setErrorBanner(e instanceof Error ? e.message : 'Gagal membuka percakapan');
    }
  };

  const handleSend = async (overrideText?: string, regenerate = false) => {
    const text = (overrideText ?? input).trim();
    if (!text || isStreaming) return;

    setErrorBanner(null);
    if (!overrideText) setInput('');
    setIsStreaming(true);

    const tempAssistantId = `temp_asst_${Date.now()}`;
    const nowIso = new Date().toISOString();

    if (regenerate) {
      setMessages((prev) => {
        const next = [...prev];
        if (next.length > 0 && next[next.length - 1].role === 'assistant') {
          next.pop();
        }
        return [
          ...next,
          {
            id: tempAssistantId,
            session_id: activeSessionId || '',
            role: 'assistant',
            content: '',
            citations: [],
            created_at: nowIso,
            isStreaming: true,
            statusText: 'Menganalisis ulang pertanyaan...',
          },
        ];
      });
    } else {
      const tempUserId = `temp_usr_${Date.now()}`;
      setMessages((prev) => [
        ...prev,
        {
          id: tempUserId,
          session_id: activeSessionId || '',
          role: 'user',
          content: text,
          citations: [],
          created_at: nowIso,
        },
        {
          id: tempAssistantId,
          session_id: activeSessionId || '',
          role: 'assistant',
          content: '',
          citations: [],
          created_at: nowIso,
          isStreaming: true,
          statusText: 'Menganalisis pertanyaan & istilah fikih...',
        },
      ]);
    }

    const controller = new AbortController();
    abortRef.current = controller;

    try {
      const recentClientHistory = messages
        .filter((m) => !m.isStreaming && m.content.trim())
        .slice(-6)
        .map((m) => ({ role: m.role, content: m.content.slice(0, 600) }));

      await streamChat(
        {
          session_id: activeSessionId,
          message: text,
          source_filter: sourceFilter,
          seed: useSeed ? seedValue : null,
          regenerate,
          history: recentClientHistory,
        },
        {
          onStatus: (_stage, statusText) => {
            setMessages((prev) =>
              prev.map((m) => (m.id === tempAssistantId ? { ...m, statusText } : m)),
            );
          },
          onCitations: (payload) => {
            setActiveSessionId(payload.session_id);
            localStorage.setItem(LAST_SESSION_KEY, payload.session_id);
            if (payload.citations.length > 0) {
              setDrawerCitations(payload.citations);
            }
            setMessages((prev) =>
              prev.map((m) =>
                m.id === tempAssistantId
                  ? {
                      ...m,
                      session_id: payload.session_id,
                      citations: payload.citations,
                      grounding_tier: payload.grounding_tier,
                      query_analysis: payload.query_analysis,
                    }
                  : m,
              ),
            );
          },
          onToken: (delta) => {
            setMessages((prev) =>
              prev.map((m) =>
                m.id === tempAssistantId ? { ...m, content: m.content + delta, statusText: undefined } : m,
              ),
            );
          },
          onMetadata: (metadata) => {
            if (metadata.citation_highlights) {
              setDrawerHighlights(metadata.citation_highlights);
            }
            setMessages((prev) =>
              prev.map((m) => (m.id === tempAssistantId ? { ...m, metadata } : m)),
            );
          },
          onFollowups: (suggestions) => {
            setMessages((prev) =>
              prev.map((m) => (m.id === tempAssistantId ? { ...m, followups: suggestions } : m)),
            );
          },
          onDone: (payload) => {
            setActiveSessionId(payload.session_id);
            setSessionTitle(payload.title);
            localStorage.setItem(LAST_SESSION_KEY, payload.session_id);
            setMessages((prev) => {
              const updated = prev.map((m) =>
                m.id === tempAssistantId
                  ? {
                      ...m,
                      id: payload.message_id,
                      session_id: payload.session_id,
                      isStreaming: false,
                      statusText: undefined,
                    }
                  : m,
              );
              const stamp = new Date().toISOString();
              saveLocalSessionSnapshot({
                id: payload.session_id,
                title: payload.title,
                is_pinned: activeSessionPinned,
                seed: useSeed ? seedValue : null,
                created_at: updated[0]?.created_at || stamp,
                updated_at: stamp,
                message_count: updated.length,
                messages: updated,
              });
              return updated;
            });
            refreshSessions(historySearch, activeDrawer === 'pinned');
          },
          onError: (errMsg) => {
            setErrorBanner(errMsg);
            setMessages((prev) =>
              prev.map((m) =>
                m.id === tempAssistantId
                  ? { ...m, isStreaming: false, statusText: undefined, content: m.content || errMsg }
                  : m,
              ),
            );
          },
        },
        controller.signal,
      );
    } catch (err) {
      if ((err as Error).name !== 'AbortError') {
        const msg = err instanceof Error ? err.message : 'Koneksi ke backend terputus.';
        setErrorBanner(msg);
      }
      setMessages((prev) =>
        prev.map((m) => (m.id === tempAssistantId ? { ...m, isStreaming: false, statusText: undefined } : m)),
      );
    } finally {
      setIsStreaming(false);
      abortRef.current = null;
    }
  };

  const handleStop = () => {
    abortRef.current?.abort();
    setIsStreaming(false);
    setMessages((prev) => prev.map((m) => (m.isStreaming ? { ...m, isStreaming: false, statusText: undefined } : m)));
  };

  const handleRegenerate = () => {
    const lastUser = [...messages].reverse().find((m) => m.role === 'user');
    if (lastUser) {
      handleSend(lastUser.content, true);
    }
  };

  const handleRenameSession = async (id: string, newTitle: string) => {
    try {
      const updated = await updateSession(id, { title: newTitle });
      if (id === activeSessionId) setSessionTitle(updated.title);
      refreshSessions(historySearch, activeDrawer === 'pinned');
    } catch {
      // Ignore transient rename error
    }
  };

  const handlePinToggle = async (id: string, nextPinned: boolean) => {
    try {
      await updateSession(id, { is_pinned: nextPinned });
      if (id === activeSessionId) setActiveSessionPinned(nextPinned);
      refreshSessions(historySearch, activeDrawer === 'pinned');
    } catch {
      // Ignore transient pin error
    }
  };

  const handleDeleteSession = async (id: string) => {
    try {
      await deleteSession(id);
      if (id === activeSessionId) {
        handleNewChat();
      }
      refreshSessions(historySearch, activeDrawer === 'pinned');
    } catch {
      // Ignore transient delete error
    }
  };

  const handleOpenCitations = (
    citations: CitationItem[],
    highlightIdx?: number,
    highlights?: Record<string, string>,
  ) => {
    setDrawerCitations(citations);
    setDrawerHighlights(highlights);
    setHighlightedCitation(highlightIdx ?? null);
    setActiveDrawer('tabayyun');
  };

  const pinnedCount = sessions.filter((s) => s.is_pinned).length;

  const latestCitationCount = (() => {
    for (let i = messages.length - 1; i >= 0; i--) {
      if (messages[i].role === 'assistant' && messages[i].citations.length > 0) {
        return messages[i].citations.length;
      }
    }
    return drawerCitations.length;
  })();

  return (
    <div className="fikih-canvas-bg flex h-[100dvh] w-screen flex-col sm:flex-row overflow-hidden text-[#F8FAFC]">
      <SlimRail
        activeDrawer={activeDrawer}
        isNewChat={messages.length === 0}
        citationCount={latestCitationCount}
        pinnedCount={pinnedCount}
        onNewChat={handleNewChat}
        onToggleHistory={() => setActiveDrawer((d) => (d === 'history' ? 'none' : 'history'))}
        onTogglePinned={() => setActiveDrawer((d) => (d === 'pinned' ? 'none' : 'pinned'))}
        onToggleTabayyun={() => setActiveDrawer((d) => (d === 'tabayyun' ? 'none' : 'tabayyun'))}
        onOpenSettings={() => setSettingsOpen(true)}
      />

      <HistoryDrawer
        open={activeDrawer === 'history' || activeDrawer === 'pinned'}
        pinnedOnly={activeDrawer === 'pinned'}
        sessions={sessions}
        activeSessionId={activeSessionId}
        searchQuery={historySearch}
        onSearchChange={setHistorySearch}
        onSelectSession={handleSelectSession}
        onNewChat={handleNewChat}
        onPinToggle={handlePinToggle}
        onRename={handleRenameSession}
        onDelete={handleDeleteSession}
        onClose={() => setActiveDrawer('none')}
      />

      <main className="relative flex min-w-0 flex-1 flex-col overflow-hidden">
        {errorBanner && (
          <div className="mx-auto mt-3 flex w-full max-w-[740px] items-center justify-between rounded-xl border border-rose-500/30 bg-rose-950/60 px-4 py-2.5 text-[13px] text-rose-200 backdrop-blur-md">
            <span>{errorBanner}</span>
            <button
              type="button"
              onClick={() => setErrorBanner(null)}
              className="ml-3 text-xs font-semibold text-rose-100 underline"
            >
              Tutup
            </button>
          </div>
        )}

        <AnimatePresence mode="wait">
          {messages.length === 0 ? (
            <HeroScreen
              input={input}
              onInputChange={setInput}
              sourceFilter={sourceFilter}
              onSourceFilterChange={setSourceFilter}
              onSend={(override) => handleSend(override)}
              isStreaming={isStreaming}
            />
          ) : (
            <ChatView
              sessionTitle={sessionTitle}
              isPinned={activeSessionPinned}
              messages={messages}
              input={input}
              onInputChange={setInput}
              sourceFilter={sourceFilter}
              onSourceFilterChange={setSourceFilter}
              onSend={(override) => handleSend(override)}
              onStop={handleStop}
              onRegenerate={handleRegenerate}
              onRenameSession={(newTitle) => activeSessionId && handleRenameSession(activeSessionId, newTitle)}
              onToggleBookmark={() => activeSessionId && handlePinToggle(activeSessionId, !activeSessionPinned)}
              onNewChat={handleNewChat}
              onOpenCitations={handleOpenCitations}
              activeCitationCount={latestCitationCount}
              isStreaming={isStreaming}
            />
          )}
        </AnimatePresence>
      </main>

      <TabayyunDrawer
        open={activeDrawer === 'tabayyun'}
        citations={drawerCitations}
        highlightedIndex={highlightedCitation}
        citationHighlights={drawerHighlights}
        onClose={() => setActiveDrawer('none')}
      />

      <SettingsModal
        open={settingsOpen}
        sourceFilter={sourceFilter}
        onSourceFilterChange={setSourceFilter}
        useSeed={useSeed}
        onUseSeedChange={setUseSeed}
        seedValue={seedValue}
        onSeedValueChange={setSeedValue}
        onClose={() => setSettingsOpen(false)}
      />
      <Analytics />
    </div>
  );
};

export default App;
