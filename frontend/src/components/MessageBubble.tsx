import React, { useMemo, useState } from 'react';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import { BookOpen, Check, ChevronDown, ChevronUp, Copy, Loader2, RefreshCw } from 'lucide-react';
import { ChatMessage, CitationItem, QueryAnalysis } from '../types';
import { GlowingOrb } from './GlowingOrb';

interface MessageBubbleProps {
  message: ChatMessage;
  isLatestAssistant: boolean;
  onCitationClick: (citations: CitationItem[], highlightIdx: number) => void;
  onRegenerate?: () => void;
  onSelectFollowup?: (q: string) => void;
}

/**
 * Turns inline markers like [1], [2] inside markdown text into clickable markdown links
 * using a safe internal hash URI (#cite-1), keeping ReactMarkdown XSS-safe (no raw HTML).
 */
function linkifyCitations(md: string, maxCite: number): string {
  if (!md || maxCite <= 0) return md;
  // Avoid matching Surah numbers written as "QS. Al-Ma'idah [5]: 3".
  return md.replace(/\[(\d{1,2})\](?!\s*:)(?!\()/g, (match, numStr) => {
    const idx = Number(numStr);
    if (idx >= 1 && idx <= maxCite) {
      return `[[${idx}]](#cite-${idx})`;
    }
    return match;
  });
}

export const MessageBubble: React.FC<MessageBubbleProps> = ({
  message,
  isLatestAssistant,
  onCitationClick,
  onRegenerate,
  onSelectFollowup,
}) => {
  const [copied, setCopied] = useState(false);
  const [showAnalysis, setShowAnalysis] = useState(false);

  const processedContent = useMemo(
    () => linkifyCitations(message.content, message.citations?.length || 0),
    [message.content, message.citations?.length],
  );

  if (message.role === 'user') {
    return (
      <div className="flex justify-end py-2">
        <div className="max-w-[82%] rounded-[20px] rounded-tr-[6px] border border-white/[0.08] bg-[#162030] px-4 py-3 text-[15px] leading-relaxed text-[#F8FAFC]">
          {message.content}
        </div>
      </div>
    );
  }

  const qa = message.query_analysis as QueryAnalysis | undefined;
  const citationCount = message.citations?.length || 0;

  const handleCopy = async () => {
    try {
      await navigator.clipboard.writeText(message.content);
      setCopied(true);
      setTimeout(() => setCopied(false), 1800);
    } catch {
      // Clipboard unavailable in restricted context
    }
  };

  return (
    <div className="flex items-start gap-3.5 py-3">
      <div className="mt-0.5 shrink-0">
        <GlowingOrb size={28} active={Boolean(message.isStreaming)} />
      </div>

      <div className="min-w-0 flex-1">
        {/* Thinking / Analysis Pill */}
        {message.isStreaming && message.statusText && !message.content ? (
          <div className="inline-flex items-center gap-2 rounded-full border border-[#38BDF8]/20 bg-[#101823]/80 px-3 py-1.5 text-[12.5px] text-[#93C5FD]">
            <Loader2 className="h-3.5 w-3.5 animate-spin text-[#38BDF8]" />
            <span>{message.statusText}</span>
          </div>
        ) : citationCount > 0 || (qa && qa.standalone_question) ? (
          <div className="mb-2.5">
            <button
              type="button"
              onClick={() => setShowAnalysis((prev) => !prev)}
              className="inline-flex items-center gap-1.5 rounded-full border border-white/[0.08] bg-[#101722]/75 px-3 py-1 text-[12px] font-medium text-[#94A3B8] transition-colors hover:border-[#38BDF8]/30 hover:text-[#E2E8F0]"
            >
              <span>
                {citationCount > 0
                  ? `Analisis & ${citationCount} rujukan ditemukan`
                  : 'Analisis pertanyaan selesai'}
              </span>
              {showAnalysis ? <ChevronUp className="h-3.5 w-3.5" /> : <ChevronDown className="h-3.5 w-3.5" />}
            </button>

            {showAnalysis && qa && (
              <div className="mt-2 rounded-xl border border-white/[0.07] bg-[#0E141E]/85 px-3.5 py-2.5 text-[12px] text-[#94A3B8]">
                {qa.standalone_question && (
                  <p className="mb-1 text-[#CBD5E1]">
                    <span className="text-[#7C8798]">Fokus pertanyaan:</span> {qa.standalone_question}
                  </p>
                )}
                {qa.fiqh_keywords_arabic_id && qa.fiqh_keywords_arabic_id.length > 0 && (
                  <p className="text-[#8E99A8]">
                    <span className="text-[#7C8798]">Istilah fikih:</span> {qa.fiqh_keywords_arabic_id.join(', ')}
                  </p>
                )}
              </div>
            )}
          </div>
        ) : null}

        {/* Streaming Markdown Response */}
        {message.content && (
          <div className="fikih-prose">
            <ReactMarkdown
              remarkPlugins={[remarkGfm]}
              components={{
                a: ({ href, children }) => {
                  if (href && href.startsWith('#cite-')) {
                    const idx = Number(href.replace('#cite-', ''));
                    return (
                      <button
                        type="button"
                        onClick={() => onCitationClick(message.citations, idx)}
                        title={`Lihat rujukan [${idx}]`}
                        className="mx-0.5 inline-flex h-[19px] min-w-[20px] -translate-y-[1px] items-center justify-center rounded-md border border-[#38BDF8]/35 bg-[#22A7E0]/15 px-1.5 text-[11px] font-semibold text-[#7DD3FC] transition-colors hover:bg-[#22A7E0]/30 hover:text-white"
                      >
                        {idx}
                      </button>
                    );
                  }
                  const safe = href && (href.startsWith('https://') || href.startsWith('http://')) ? href : undefined;
                  return (
                    <a
                      href={safe}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="text-[#38BDF8] underline decoration-[#38BDF8]/40 hover:decoration-[#38BDF8]"
                    >
                      {children}
                    </a>
                  );
                },
              }}
            >
              {processedContent}
            </ReactMarkdown>
            {message.isStreaming && (
              <span className="ml-1 inline-block h-4 w-1.5 animate-pulse rounded-sm bg-[#38BDF8] align-middle" />
            )}
          </div>
        )}

        {/* Action Bar below finished AI message */}
        {!message.isStreaming && message.content && (
          <div className="mt-3 flex flex-wrap items-center gap-1.5">
            <button
              type="button"
              onClick={handleCopy}
              className="inline-flex h-8 items-center gap-1.5 rounded-lg px-2.5 text-[12px] text-[#8E99A8] transition-colors hover:bg-white/[0.06] hover:text-[#F8FAFC]"
            >
              {copied ? <Check className="h-3.5 w-3.5 text-emerald-400" /> : <Copy className="h-3.5 w-3.5" />}
              <span>{copied ? 'Disalin' : 'Salin'}</span>
            </button>

            {isLatestAssistant && onRegenerate && (
              <button
                type="button"
                onClick={onRegenerate}
                className="inline-flex h-8 items-center gap-1.5 rounded-lg px-2.5 text-[12px] text-[#8E99A8] transition-colors hover:bg-white/[0.06] hover:text-[#F8FAFC]"
              >
                <RefreshCw className="h-3.5 w-3.5" />
                <span>Buat Ulang</span>
              </button>
            )}

            {citationCount > 0 && (
              <button
                type="button"
                onClick={() => onCitationClick(message.citations, 1)}
                className="inline-flex h-8 items-center gap-1.5 rounded-lg border border-[#38BDF8]/20 bg-[#101823]/70 px-2.5 text-[12px] font-medium text-[#7DD3FC] transition-colors hover:border-[#38BDF8]/45 hover:bg-[#162334]"
              >
                <BookOpen className="h-3.5 w-3.5" />
                <span>Lihat {citationCount} Rujukan</span>
              </button>
            )}
          </div>
        )}

        {/* Dynamic Contextual Follow-up Chips */}
        {!message.isStreaming &&
          isLatestAssistant &&
          message.followups &&
          message.followups.length > 0 &&
          onSelectFollowup && (
            <div className="mt-4 flex flex-wrap gap-2">
              {message.followups.map((q, i) => (
                <button
                  key={i}
                  type="button"
                  onClick={() => onSelectFollowup(q)}
                  className="rounded-full border border-white/[0.08] bg-[#101722]/75 px-3.5 py-1.5 text-left text-[12.5px] text-[#CBD5E1] transition-all hover:border-[#38BDF8]/40 hover:bg-[#152030] hover:text-white"
                >
                  {q}
                </button>
              ))}
            </div>
          )}
      </div>
    </div>
  );
};
