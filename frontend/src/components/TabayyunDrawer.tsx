import React, { useEffect, useRef } from 'react';
import { AnimatePresence, motion } from 'framer-motion';
import { BookOpen, ExternalLink, X } from 'lucide-react';
import { safeExternalUrl } from '../api/client';
import { CitationItem } from '../types';

const SOURCE_LABELS: Record<string, string> = {
  fatwa_mui: 'Fatwa MUI',
  dsn_mui: 'Fatwa DSN-MUI',
  kitab_kuning: 'Kitab Fikih',
  tafsir: "Al-Qur'an & Tafsir",
};

interface TabayyunDrawerProps {
  open: boolean;
  citations: CitationItem[];
  highlightedIndex: number | null;
  citationHighlights?: Record<string, string>;
  onClose: () => void;
}

function renderHighlightedExcerpt(excerpt: string, phrase?: string): React.ReactNode {
  if (!phrase || phrase.trim().length < 6) return excerpt;
  const cleanPhrase = phrase.trim().replace(/^["""'']+|["""''.]+$/g, '');
  const lowExcerpt = excerpt.toLowerCase();
  let matchStr = cleanPhrase;
  let idx = lowExcerpt.indexOf(matchStr.toLowerCase());

  // Fallback to a 5-word anchor if LLM slightly truncated or punctuated the phrase differently
  if (idx === -1) {
    const words = cleanPhrase.split(/\s+/).filter(Boolean);
    if (words.length >= 4) {
      const anchor = words.slice(0, Math.min(5, words.length)).join(' ');
      idx = lowExcerpt.indexOf(anchor.toLowerCase());
      if (idx !== -1) {
        const endDot = excerpt.indexOf('.', idx + anchor.length);
        matchStr =
          endDot !== -1 && endDot - idx <= 160
            ? excerpt.slice(idx, endDot + 1)
            : excerpt.slice(idx, Math.min(excerpt.length, idx + cleanPhrase.length));
      }
    }
  }

  if (idx === -1) return excerpt;
  return (
    <>
      {excerpt.slice(0, idx)}
      <mark className="rounded bg-[#38BDF8]/25 px-1 py-0.5 text-[#F8FAFC] ring-1 ring-[#38BDF8]/30">
        {excerpt.slice(idx, idx + matchStr.length)}
      </mark>
      {excerpt.slice(idx + matchStr.length)}
    </>
  );
}

export const TabayyunDrawer: React.FC<TabayyunDrawerProps> = ({
  open,
  citations,
  highlightedIndex,
  citationHighlights,
  onClose,
}) => {
  const cardRefs = useRef<Record<number, HTMLDivElement | null>>({});

  useEffect(() => {
    if (!open) return;
    const onEsc = (e: KeyboardEvent) => {
      if (e.key === 'Escape') onClose();
    };
    document.addEventListener('keydown', onEsc);
    return () => document.removeEventListener('keydown', onEsc);
  }, [open, onClose]);

  useEffect(() => {
    if (open && highlightedIndex && cardRefs.current[highlightedIndex]) {
      cardRefs.current[highlightedIndex]?.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
    }
  }, [open, highlightedIndex]);

  return (
    <AnimatePresence>
      {open && (
        <>
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            onClick={onClose}
            className="fixed inset-0 z-30 bg-black/45 lg:hidden"
          />

          <motion.aside
            initial={{ x: 380, opacity: 0.4 }}
            animate={{ x: 0, opacity: 1 }}
            exit={{ x: 380, opacity: 0 }}
            transition={{ duration: 0.24, ease: 'easeOut' }}
            aria-label="Panel Rujukan Asli (Tabayyun)"
            className="fixed lg:relative right-0 top-0 z-40 flex h-full w-full max-w-[380px] shrink-0 flex-col border-l border-white/[0.08] bg-[#0B1018]/94 backdrop-blur-xl"
          >
            <div className="flex items-center justify-between border-b border-white/[0.06] px-4 py-3.5">
              <div className="flex items-center gap-2">
                <BookOpen className="h-4 w-4 text-[#38BDF8]" />
                <div>
                  <h2 className="text-[14px] font-semibold text-[#F8FAFC]">Rujukan Asli (Tabayyun)</h2>
                  <p className="text-[11.5px] text-[#9AA8BA]">Verifikasi teks dalil &amp; metadata resmi</p>
                </div>
              </div>
              <button
                type="button"
                onClick={onClose}
                title="Tutup panel rujukan"
                aria-label="Tutup panel rujukan"
                className="flex h-8 w-8 items-center justify-center rounded-lg text-[#94A3B8] hover:bg-white/[0.06] hover:text-white"
              >
                <X className="h-4 w-4" />
              </button>
            </div>

            <div className="flex-1 overflow-y-auto p-4">
              {citations.length === 0 ? (
                <div className="flex flex-col items-center justify-center px-4 py-14 text-center">
                  <BookOpen className="mb-2.5 h-7 w-7 text-[#475569]" />
                  <p className="text-[13px] font-medium text-[#9AA8BA]">Belum ada rujukan aktif</p>
                  <p className="mt-1 text-[12px] text-[#78879B]">
                    Ajukan pertanyaan fikih atau klik nomor sitasi [1] pada jawaban untuk meninjau sumber aslinya.
                  </p>
                </div>
              ) : (
                <div className="flex flex-col gap-3">
                  {citations.map((cit, i) => {
                    const idx = i + 1;
                    const isHighlighted = highlightedIndex === idx;
                    const safeHref = safeExternalUrl(cit.source_url);
                    const srcLabel = SOURCE_LABELS[cit.source_type] || cit.source_type;
                    const phrase = citationHighlights?.[String(idx)];

                    return (
                      <div
                        key={`${cit.chunk_id}-${idx}`}
                        ref={(el) => {
                          cardRefs.current[idx] = el;
                        }}
                        className={`rounded-2xl border p-3.5 transition-all duration-200 ${
                          isHighlighted
                            ? 'border-[#38BDF8]/55 bg-[#122033]/92 shadow-[0_0_24px_rgba(34,167,224,0.16)]'
                            : 'border-white/[0.07] bg-[#101722]/78'
                        }`}
                      >
                        <div className="mb-2 flex items-center justify-between gap-2">
                          <span className="inline-flex items-center gap-1.5 rounded-md bg-[#22A7E0]/15 px-2 py-0.5 text-[11px] font-semibold text-[#7DD3FC]">
                            [{idx}] {srcLabel}
                          </span>
                          <span className="text-[11px] capitalize text-[#9AA8BA]">{cit.topic_category}</span>
                        </div>

                        <h3 className="text-[13.5px] font-semibold leading-snug text-[#F8FAFC]">{cit.title}</h3>
                        <div className="mt-1.5 space-y-0.5 text-[11.5px] text-[#9AA8BA]">
                          <p>
                            <span className="text-[#78879B]">Rujukan:</span> {cit.reference_number}
                          </p>
                          <p>
                            <span className="text-[#78879B]">Pengarang / Lembaga:</span> {cit.author_or_issuer} ({cit.year})
                          </p>
                        </div>

                        <blockquote className="mt-2.5 rounded-r-lg border-l-2 border-[#38BDF8]/50 bg-[#080B10]/75 px-3 py-2 text-[12.5px] leading-relaxed text-[#CBD5E1]">
                          {renderHighlightedExcerpt(cit.excerpt, phrase)}
                        </blockquote>

                        {safeHref && (
                          <a
                            href={safeHref}
                            target="_blank"
                            rel="noopener noreferrer"
                            className="mt-2.5 inline-flex items-center gap-1.5 text-[12px] font-medium text-[#7DD3FC] hover:text-[#BAE6FD] hover:underline"
                          >
                            <span>
                              {cit.source_type === 'fatwa_mui' || cit.source_type === 'dsn_mui'
                                ? 'Buka Dokumen / Portal Resmi MUI'
                                : cit.source_type === 'tafsir'
                                  ? 'Buka Tafsir Kemenag RI'
                                  : 'Buka Sumber Kitab'}
                            </span>
                            <ExternalLink className="h-3 w-3" />
                          </a>
                        )}
                      </div>
                    );
                  })}
                </div>
              )}
            </div>
          </motion.aside>
        </>
      )}
    </AnimatePresence>
  );
};
