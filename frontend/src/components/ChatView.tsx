import React, { useEffect, useRef, useState } from 'react';
import { motion } from 'framer-motion';
import { BookOpen, Check, Pencil, Plus } from 'lucide-react';
import { ChatMessage, CitationItem, SourceFilter } from '../types';
import { CommandBox } from './CommandBox';
import { MessageBubble } from './MessageBubble';

interface ChatViewProps {
  sessionTitle: string;
  isPinned: boolean;
  messages: ChatMessage[];
  input: string;
  onInputChange: (val: string) => void;
  sourceFilter: SourceFilter;
  onSourceFilterChange: (val: SourceFilter) => void;
  onSend: (overrideText?: string) => void;
  onStop: () => void;
  onRegenerate: () => void;
  onRenameSession: (newTitle: string) => void;
  onToggleBookmark: () => void;
  onNewChat: () => void;
  onOpenCitations: (citations: CitationItem[], highlightIdx?: number, highlights?: Record<string, string>) => void;
  activeCitationCount: number;
  isStreaming: boolean;
}

export const ChatView: React.FC<ChatViewProps> = ({
  sessionTitle,
  isPinned,
  messages,
  input,
  onInputChange,
  sourceFilter,
  onSourceFilterChange,
  onSend,
  onStop,
  onRegenerate,
  onRenameSession,
  onToggleBookmark,
  onNewChat,
  onOpenCitations,
  activeCitationCount,
  isStreaming,
}) => {
  const bottomRef = useRef<HTMLDivElement | null>(null);
  const [editingTitle, setEditingTitle] = useState(false);
  const [titleDraft, setTitleDraft] = useState(sessionTitle);

  useEffect(() => {
    setTitleDraft(sessionTitle);
  }, [sessionTitle]);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth', block: 'end' });
  }, [messages.length, messages[messages.length - 1]?.content]);

  const commitTitle = () => {
    const trimmed = titleDraft.trim();
    if (trimmed && trimmed !== sessionTitle) {
      onRenameSession(trimmed);
    } else {
      setTitleDraft(sessionTitle);
    }
    setEditingTitle(false);
  };

  const latestAssistantIdx = (() => {
    for (let i = messages.length - 1; i >= 0; i--) {
      if (messages[i].role === 'assistant') return i;
    }
    return -1;
  })();

  const latestCitationBundle = (() => {
    for (let i = messages.length - 1; i >= 0; i--) {
      if (messages[i].role === 'assistant' && messages[i].citations.length > 0) {
        return {
          citations: messages[i].citations,
          highlights: messages[i].metadata?.citation_highlights,
        };
      }
    }
    return { citations: [] as CitationItem[], highlights: undefined };
  })();

  return (
    <motion.div
      key="chat-view"
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      exit={{ opacity: 0 }}
      transition={{ duration: 0.2 }}
      className="relative flex h-full w-full flex-col overflow-hidden"
    >
      {/* Top Minimal Header (52px) */}
      <div className="flex h-[52px] shrink-0 items-center justify-between border-b border-white/[0.06] bg-[#080B10]/70 px-4 sm:px-6 backdrop-blur-md">
        <div className="flex min-w-0 items-center gap-2">
          {editingTitle ? (
            <div className="flex items-center gap-1.5">
              <input
                type="text"
                value={titleDraft}
                onChange={(e) => setTitleDraft(e.target.value)}
                onBlur={commitTitle}
                onKeyDown={(e) => {
                  if (e.key === 'Enter') commitTitle();
                  if (e.key === 'Escape') {
                    setTitleDraft(sessionTitle);
                    setEditingTitle(false);
                  }
                }}
                autoFocus
                className="w-56 sm:w-72 rounded-lg border border-[#38BDF8]/40 bg-[#0E141E] px-2.5 py-1 text-[13.5px] font-medium text-[#F8FAFC] focus:outline-none"
              />
              <button
                type="button"
                onClick={commitTitle}
                aria-label="Simpan judul"
                className="flex h-7 w-7 items-center justify-center rounded-lg bg-[#22A7E0]/20 text-[#7DD3FC]"
              >
                <Check className="h-3.5 w-3.5" />
              </button>
            </div>
          ) : (
            <button
              type="button"
              onClick={() => setEditingTitle(true)}
              title="Klik untuk ubah judul percakapan"
              className="group flex min-w-0 items-center gap-2 rounded-lg px-2 py-1 text-left transition-colors hover:bg-white/[0.05]"
            >
              <span className="truncate text-[14px] font-semibold text-[#F1F5F9]">
                {sessionTitle || 'Percakapan Baru'}
              </span>
              <Pencil className="h-3 w-3 shrink-0 text-[#64748B] opacity-0 transition-opacity group-hover:opacity-100" />
            </button>
          )}
        </div>

        <div className="flex items-center gap-2">
          <button
            type="button"
            onClick={onNewChat}
            className="inline-flex h-8 items-center gap-1.5 rounded-full border border-white/[0.08] bg-[#111824]/80 px-3 text-[12px] font-medium text-[#CBD5E1] transition-colors hover:border-[#38BDF8]/35 hover:text-white"
          >
            <Plus className="h-3.5 w-3.5" />
            <span className="hidden sm:inline">Chat Baru</span>
          </button>

          <button
            type="button"
            onClick={() => onOpenCitations(latestCitationBundle.citations, 1, latestCitationBundle.highlights)}
            className="inline-flex h-8 items-center gap-1.5 rounded-full border border-[#38BDF8]/25 bg-[#101B29]/90 px-3 text-[12px] font-medium text-[#7DD3FC] transition-colors hover:border-[#38BDF8]/50 hover:bg-[#152538]"
          >
            <BookOpen className="h-3.5 w-3.5" />
            <span className="hidden sm:inline">Sumber Rujukan</span>
            {activeCitationCount > 0 && (
              <span className="flex h-[18px] min-w-[18px] items-center justify-center rounded-full bg-[#22A7E0] px-1 text-[10px] font-bold text-[#06131E]">
                {activeCitationCount}
              </span>
            )}
          </button>
        </div>
      </div>

      {/* Scrollable Message Stream */}
      <div className="flex-1 overflow-y-auto px-4 pt-6 pb-48 sm:px-6">
        <div className="mx-auto flex w-full max-w-[780px] flex-col gap-2">
          {messages.map((msg, idx) => (
            <MessageBubble
              key={msg.id}
              message={msg}
              isLatestAssistant={idx === latestAssistantIdx}
              isBookmarked={isPinned}
              onToggleBookmark={onToggleBookmark}
              onCitationClick={(cits, hIdx, hl) => onOpenCitations(cits, hIdx, hl)}
              onRegenerate={idx === latestAssistantIdx ? onRegenerate : undefined}
              onSelectFollowup={(q) => onSend(q)}
            />
          ))}
          <div ref={bottomRef} className="h-8" />
        </div>
      </div>

      {/* Sticky Bottom Prompt Box with smooth top fade */}
      <div className="pointer-events-none absolute inset-x-0 bottom-0 bg-gradient-to-t from-[#080B10] via-[#080B10]/90 to-transparent px-4 pt-8 pb-4 sm:px-6">
        <div className="pointer-events-auto mx-auto w-full max-w-[780px]">
          <CommandBox
            value={input}
            onChange={onInputChange}
            sourceFilter={sourceFilter}
            onSourceFilterChange={onSourceFilterChange}
            onSend={() => onSend()}
            onStop={onStop}
            isStreaming={isStreaming}
            showTopStrip={false}
            compact={true}
          />
        </div>
      </div>
    </motion.div>
  );
};
