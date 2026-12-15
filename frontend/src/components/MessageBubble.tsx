import React, { useMemo, useState } from 'react';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import {
  Bookmark,
  BookOpen,
  Check,
  ChevronDown,
  ChevronUp,
  Copy,
  Flag,
  Loader2,
  RefreshCw,
  Scale,
} from 'lucide-react';
import { submitDalilReport } from '../api/client';
import { ArabicSourceItem, ChatMessage, CitationItem, MazhabOpinion, QueryAnalysis } from '../types';
import { FikihEmblem } from './FikihEmblem';

interface MessageBubbleProps {
  message: ChatMessage;
  isLatestAssistant: boolean;
  isBookmarked: boolean;
  onToggleBookmark?: () => void;
  onCitationClick: (citations: CitationItem[], highlightIdx: number, highlights?: Record<string, string>) => void;
  onRegenerate?: () => void;
  onSelectFollowup?: (q: string) => void;
}

const REPORT_REASONS = [
  'Teks Arab salah',
  'Nomor ayat/hadis tidak cocok',
  'Terjemahan melenceng',
  'Konteks hukum kurang tepat',
];

function stripArabicHarakat(text: string): string {
  return text.replace(/[\u064B-\u065F\u0670\u06D6-\u06ED]/g, '');
}

function linkifyCitations(md: string, maxCite: number): string {
  if (!md || maxCite <= 0) return md;
  // Convert both single [1] and grouped [1, 4] citations into clickable pills;
  // ignore Surah numbers written as "QS. Al-Ma'idah [5]: 3".
  return md.replace(/\[(\d{1,2}(?:\s*,\s*\d{1,2})*)\](?!\s*:)(?!\()/g, (match, inner: string) => {
    const nums = inner
      .split(',')
      .map((s) => Number(s.trim()))
      .filter((n) => Number.isFinite(n) && n >= 1 && n <= maxCite);
    if (nums.length === 0) return match;
    return nums.map((idx) => `[[${idx}]](#cite-${idx})`).join(' ');
  });
}

function statusBadgeStyle(status: string): string {
  const low = status.toLowerCase();
  if (low.includes('haram')) return 'border-rose-400/40 bg-rose-500/15 text-rose-200';
  if (low.includes('wajib')) return 'border-sky-400/40 bg-sky-500/15 text-sky-200';
  if (low.includes('sunnah') || low.includes('mubah') || low.includes('boleh')) {
    return 'border-emerald-400/40 bg-emerald-500/15 text-emerald-200';
  }
  if (low.includes('makruh')) return 'border-amber-400/40 bg-amber-500/15 text-amber-200';
  if (low.includes('khilaf')) return 'border-violet-400/40 bg-violet-500/15 text-violet-200';
  return 'border-[#38BDF8]/35 bg-[#22A7E0]/15 text-[#BAE6FD]';
}

const ArabicDalilBlock: React.FC<{ sources: ArabicSourceItem[] }> = ({ sources }) => {
  const [showHarakat, setShowHarakat] = useState(true);
  const [showTranslation, setShowTranslation] = useState(true);

  if (!sources || sources.length === 0) return null;

  return (
    <div className="my-4 space-y-3">
      {sources.map((src, idx) => {
        const arabicDisplay = showHarakat ? src.arabic_text : stripArabicHarakat(src.arabic_text);
        return (
          <div
            key={idx}
            className="rounded-2xl border border-[#38BDF8]/18 bg-[#0D1521]/90 p-4"
          >
            <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
              <div className="flex flex-wrap items-center gap-2">
                <span className="rounded-md bg-[#22A7E0]/15 px-2 py-0.5 text-[11px] font-semibold text-[#7DD3FC]">
                  {src.source_type}
                </span>
                <span className="text-[12.5px] font-semibold text-[#F1F5F9]">{src.reference}</span>
                {src.grade && (
                  <span className="rounded-md border border-emerald-400/30 bg-emerald-500/15 px-2 py-0.5 text-[11px] font-medium text-emerald-200">
                    Derajat: {src.grade}
                  </span>
                )}
              </div>

              <div className="flex items-center gap-1.5">
                <button
                  type="button"
                  onClick={() => setShowHarakat((v) => !v)}
                  className="rounded-md border border-white/[0.08] bg-[#141D2B] px-2 py-1 text-[11px] text-[#CBD5E1] hover:border-[#38BDF8]/35 hover:text-white"
                >
                  {showHarakat ? 'Harakat: Aktif' : 'Harakat: Gundul'}
                </button>
                <button
                  type="button"
                  onClick={() => setShowTranslation((v) => !v)}
                  className="rounded-md border border-white/[0.08] bg-[#141D2B] px-2 py-1 text-[11px] text-[#CBD5E1] hover:border-[#38BDF8]/35 hover:text-white"
                >
                  {showTranslation ? 'Sembunyikan Arti' : 'Tampilkan Arti'}
                </button>
              </div>
            </div>

            <p
              dir="rtl"
              lang="ar"
              className="font-arabic text-right text-[22px] leading-[2.15] text-[#F8FAFC]"
            >
              {arabicDisplay}
            </p>

            {showTranslation && src.translation && (
              <p className="mt-3 border-t border-white/[0.06] pt-2.5 text-[13.5px] leading-relaxed text-[#CBD5E1]">
                &ldquo;{src.translation}&rdquo;
              </p>
            )}

            {src.metadata_detail && (
              <p className="mt-1.5 text-[11.5px] text-[#8E9DB2]">{src.metadata_detail}</p>
            )}
          </div>
        );
      })}
    </div>
  );
};

const MazhabTabsBlock: React.FC<{ opinions: MazhabOpinion[] }> = ({ opinions }) => {
  const [activeIdx, setActiveIdx] = useState(0);
  if (!opinions || opinions.length < 2) return null;
  const active = opinions[Math.min(activeIdx, opinions.length - 1)];

  return (
    <div className="my-4 rounded-2xl border border-white/[0.08] bg-[#0E1520]/90 p-4">
      <div className="mb-3 flex items-center gap-2 text-[12.5px] font-semibold text-[#F1F5F9]">
        <Scale className="h-4 w-4 text-[#38BDF8]" />
        <span>Perbandingan Pandangan Mazhab &amp; Rujukan (Khilafiyah)</span>
      </div>

      <div role="tablist" className="mb-3 flex flex-wrap gap-1.5 border-b border-white/[0.07] pb-2.5">
        {opinions.map((op, i) => {
          const selected = i === activeIdx;
          return (
            <button
              key={op.mazhab + i}
              type="button"
              role="tab"
              aria-selected={selected}
              onClick={() => setActiveIdx(i)}
              className={`rounded-lg px-3 py-1.5 text-[12px] font-medium transition-colors ${
                selected
                  ? 'bg-[#22A7E0] text-white'
                  : 'bg-[#141D2B] text-[#AAB6C6] hover:bg-[#1A2638] hover:text-white'
              }`}
            >
              {op.mazhab}
            </button>
          );
        })}
      </div>

      <div role="tabpanel" className="space-y-1.5 text-[13.5px] leading-relaxed text-[#E2E8F0]">
        <p>{active.ringkasan}</p>
        {active.dalil && (
          <p className="text-[12.5px] text-[#9AA8BA]">
            <span className="font-semibold text-[#CBD5E1]">Landasan/Dalil:</span> {active.dalil}
          </p>
        )}
      </div>
    </div>
  );
};

export const MessageBubble: React.FC<MessageBubbleProps> = ({
  message,
  isLatestAssistant,
  isBookmarked,
  onToggleBookmark,
  onCitationClick,
  onRegenerate,
  onSelectFollowup,
}) => {
  const [copied, setCopied] = useState(false);
  const [showAnalysis, setShowAnalysis] = useState(false);
  const [reportOpen, setReportOpen] = useState(false);
  const [reportReason, setReportReason] = useState(REPORT_REASONS[0]);
  const [reportDetails, setReportDetails] = useState('');
  const [reportSent, setReportSent] = useState(false);
  const [reportSubmitting, setReportSubmitting] = useState(false);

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
  const meta = message.metadata;
  const khulashah = meta?.khulashah;
  const arabicSources = meta?.arabic_sources || [];
  const mazhabOpinions = meta?.mazhab_comparison || [];
  const highlights = meta?.citation_highlights;
  const citationCount = message.citations?.length || 0;

  const handleCopyWithCitations = async () => {
    const blocks: string[] = [];
    if (khulashah) {
      blocks.push(`[Kesimpulan Hukum: ${khulashah.status_hukum} — ${khulashah.rujukan_utama}]\n${khulashah.ringkasan}`);
    }
    blocks.push(message.content);
    if (citationCount > 0) {
      const refs = message.citations
        .map((c, i) => `[${i + 1}] ${c.title} (${c.reference_number}, ${c.author_or_issuer}, ${c.year})`)
        .join('\n');
      blocks.push(`Daftar Rujukan:\n${refs}`);
    }
    blocks.push(
      'Catatan: Disalin dari FIKIH AI (rujukan literatur awal, bukan fatwa mutlak).',
    );
    try {
      await navigator.clipboard.writeText(blocks.join('\n\n'));
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    } catch {
      // Clipboard unavailable
    }
  };

  const handleSubmitReport = async () => {
    setReportSubmitting(true);
    try {
      await submitDalilReport({
        session_id: message.session_id || null,
        message_id: message.id,
        reason: reportReason,
        details: reportDetails,
      });
      setReportSent(true);
      setReportOpen(false);
      setReportDetails('');
    } catch {
      // Keep form open so user can retry
    } finally {
      setReportSubmitting(false);
    }
  };

  return (
    <div className="flex items-start gap-3.5 py-3">
      <div className="mt-0.5 shrink-0">
        <FikihEmblem size={28} spinning={Boolean(message.isStreaming)} />
      </div>

      <div className="min-w-0 flex-1">
        {/* Thinking / Analysis Pill */}
        {message.isStreaming && message.statusText && !message.content ? (
          <div className="inline-flex items-center gap-2 rounded-full border border-[#38BDF8]/20 bg-[#101823]/80 px-3 py-1.5 text-[12.5px] text-[#93C5FD]">
            <Loader2 className="h-3.5 w-3.5 animate-spin text-[#38BDF8]" />
            <span>{message.statusText}</span>
          </div>
        ) : citationCount > 0 || (qa && qa.standalone_question) ? (
          <div className="mb-3">
            <button
              type="button"
              onClick={() => setShowAnalysis((prev) => !prev)}
              className="inline-flex items-center gap-1.5 rounded-full border border-white/[0.08] bg-[#101722]/75 px-3 py-1 text-[12px] font-medium text-[#9AA8BA] transition-colors hover:border-[#38BDF8]/30 hover:text-[#E2E8F0]"
            >
              <span>
                {citationCount > 0 ? `Analisis & ${citationCount} rujukan ditemukan` : 'Analisis pertanyaan selesai'}
              </span>
              {showAnalysis ? <ChevronUp className="h-3.5 w-3.5" /> : <ChevronDown className="h-3.5 w-3.5" />}
            </button>

            {showAnalysis && qa && (
              <div className="mt-2 rounded-xl border border-white/[0.07] bg-[#0E141E]/85 px-3.5 py-2.5 text-[12px] text-[#9AA8BA]">
                {qa.standalone_question && (
                  <p className="mb-1 text-[#CBD5E1]">
                    <span className="text-[#8494A7]">Fokus pertanyaan:</span> {qa.standalone_question}
                  </p>
                )}
                {qa.fiqh_keywords_arabic_id && qa.fiqh_keywords_arabic_id.length > 0 && (
                  <p className="text-[#9AA8BA]">
                    <span className="text-[#8494A7]">Istilah fikih:</span> {qa.fiqh_keywords_arabic_id.join(', ')}
                  </p>
                )}
              </div>
            )}
          </div>
        ) : null}

        {/* 1. Kartu Kesimpulan Hukum (Khulashah) */}
        {!message.isStreaming && khulashah && khulashah.status_hukum && (
          <div className="mb-4 rounded-2xl border border-[#38BDF8]/22 bg-[#0F1926]/90 p-4">
            <div className="mb-2 flex flex-wrap items-center gap-2">
              <span
                className={`inline-flex items-center rounded-full border px-2.5 py-0.5 text-[11.5px] font-bold tracking-wide ${statusBadgeStyle(
                  khulashah.status_hukum,
                )}`}
              >
                {khulashah.status_hukum}
              </span>
              {khulashah.rujukan_utama && (
                <span className="rounded-full border border-white/[0.09] bg-[#152132] px-2.5 py-0.5 text-[11.5px] font-medium text-[#CBD5E1]">
                  {khulashah.rujukan_utama}
                </span>
              )}
            </div>
            {khulashah.ringkasan && (
              <p className="text-[14px] font-medium leading-relaxed text-[#F1F5F9]">{khulashah.ringkasan}</p>
            )}
          </div>
        )}

        {/* 2. Streaming Markdown Response with Clickable [1], [2] Inline Citations */}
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
                        onClick={() => onCitationClick(message.citations, idx, highlights)}
                        title={`Lihat teks asli & sorotan rujukan [${idx}]`}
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

        {/* 3. Bilingual Arabic Source Card(s) */}
        {!message.isStreaming && arabicSources.length > 0 && <ArabicDalilBlock sources={arabicSources} />}

        {/* 4. Mazhab Comparison Tabs (Khilafiyah) */}
        {!message.isStreaming && mazhabOpinions.length >= 2 && <MazhabTabsBlock opinions={mazhabOpinions} />}

        {/* 5. Utilities Bar (Copy with Citations, Bookmark, Regenerate, View Sources, Report Error) */}
        {!message.isStreaming && message.content && (
          <>
            <div className="mt-3.5 flex flex-wrap items-center gap-1.5">
              <button
                type="button"
                onClick={handleCopyWithCitations}
                title="Salin jawaban lengkap beserta daftar rujukan (siap kirim ke WhatsApp)"
                className="inline-flex h-8 items-center gap-1.5 rounded-lg px-2.5 text-[12px] text-[#9AA8BA] transition-colors hover:bg-white/[0.06] hover:text-[#F8FAFC]"
              >
                {copied ? <Check className="h-3.5 w-3.5 text-emerald-400" /> : <Copy className="h-3.5 w-3.5" />}
                <span>{copied ? 'Disalin + Rujukan' : 'Salin & Rujukan'}</span>
              </button>

              {onToggleBookmark && (
                <button
                  type="button"
                  onClick={onToggleBookmark}
                  className={`inline-flex h-8 items-center gap-1.5 rounded-lg px-2.5 text-[12px] transition-colors hover:bg-white/[0.06] ${
                    isBookmarked ? 'text-[#38BDF8]' : 'text-[#9AA8BA] hover:text-[#F8FAFC]'
                  }`}
                >
                  <Bookmark className={`h-3.5 w-3.5 ${isBookmarked ? 'fill-current' : ''}`} />
                  <span>{isBookmarked ? 'Tersimpan' : 'Bookmark'}</span>
                </button>
              )}

              {isLatestAssistant && onRegenerate && (
                <button
                  type="button"
                  onClick={onRegenerate}
                  className="inline-flex h-8 items-center gap-1.5 rounded-lg px-2.5 text-[12px] text-[#9AA8BA] transition-colors hover:bg-white/[0.06] hover:text-[#F8FAFC]"
                >
                  <RefreshCw className="h-3.5 w-3.5" />
                  <span>Buat Ulang</span>
                </button>
              )}

              {citationCount > 0 && (
                <button
                  type="button"
                  onClick={() => onCitationClick(message.citations, 1, highlights)}
                  className="inline-flex h-8 items-center gap-1.5 rounded-lg border border-[#38BDF8]/25 bg-[#101823]/75 px-2.5 text-[12px] font-medium text-[#7DD3FC] transition-colors hover:border-[#38BDF8]/50 hover:bg-[#162334]"
                >
                  <BookOpen className="h-3.5 w-3.5" />
                  <span>Lihat {citationCount} Rujukan</span>
                </button>
              )}

              <button
                type="button"
                onClick={() => setReportOpen((v) => !v)}
                className={`inline-flex h-8 items-center gap-1.5 rounded-lg px-2.5 text-[12px] transition-colors hover:bg-white/[0.06] ${
                  reportSent ? 'text-emerald-300' : 'text-[#9AA8BA] hover:text-amber-200'
                }`}
              >
                <Flag className="h-3.5 w-3.5" />
                <span>{reportSent ? 'Laporan Terkirim' : 'Lapor Dalil Keliru'}</span>
              </button>
            </div>

            {/* Inline Report Dalil Error Form */}
            {reportOpen && (
              <div className="mt-2.5 rounded-xl border border-amber-400/25 bg-[#121824]/95 p-3.5">
                <p className="mb-2 text-[12.5px] font-semibold text-[#F8FAFC]">
                  Laporkan Kekeliruan Dalil atau Terjemahan
                </p>
                <div className="mb-2.5 flex flex-wrap gap-1.5">
                  {REPORT_REASONS.map((r) => (
                    <button
                      key={r}
                      type="button"
                      onClick={() => setReportReason(r)}
                      className={`rounded-full px-2.5 py-1 text-[11.5px] transition-colors ${
                        reportReason === r
                          ? 'bg-amber-400/25 text-amber-200 ring-1 ring-amber-400/45'
                          : 'bg-white/[0.05] text-[#CBD5E1] hover:bg-white/[0.1]'
                      }`}
                    >
                      {r}
                    </button>
                  ))}
                </div>
                <input
                  type="text"
                  value={reportDetails}
                  onChange={(e) => setReportDetails(e.target.value)}
                  placeholder="Catatan tambahan (opsional, mis. nomor ayat atau redaksi yang tepat)..."
                  className="mb-2.5 w-full rounded-lg border border-white/[0.1] bg-[#0B0F15] px-3 py-1.5 text-[12.5px] text-[#F1F5F9] placeholder:text-[#78879B] focus:outline-none"
                />
                <div className="flex items-center gap-2">
                  <button
                    type="button"
                    disabled={reportSubmitting}
                    onClick={handleSubmitReport}
                    className="rounded-lg bg-[#22A7E0] px-3 py-1.5 text-[12px] font-semibold text-white hover:bg-[#38BDF8] disabled:opacity-50"
                  >
                    {reportSubmitting ? 'Mengirim...' : 'Kirim Laporan'}
                  </button>
                  <button
                    type="button"
                    onClick={() => setReportOpen(false)}
                    className="rounded-lg px-2.5 py-1.5 text-[12px] text-[#9AA8BA] hover:text-white"
                  >
                    Batal
                  </button>
                </div>
              </div>
            )}

            {/* Persistent Compact Legal Disclaimer */}
            <p className="mt-2.5 text-[11.5px] leading-relaxed text-[#7F8FA4]">
              Alat bantu penelusuran literatur fikih, bukan fatwa resmi. Untuk persoalan kompleks, tetap
              konsultasikan dengan ustaz atau ulama.
            </p>
          </>
        )}

        {/* Dynamic Contextual Follow-up Chips */}
        {!message.isStreaming &&
          isLatestAssistant &&
          message.followups &&
          message.followups.length > 0 &&
          onSelectFollowup && (
            <div className="mt-3.5 flex flex-wrap gap-2">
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
