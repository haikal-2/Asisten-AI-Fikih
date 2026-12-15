import React, { useEffect, useRef, useState } from 'react';
import { ArrowUp, ChevronDown, Sparkles, Square } from 'lucide-react';
import { SourceFilter } from '../types';

const SOURCE_OPTIONS: { value: SourceFilter; label: string }[] = [
  { value: 'semua', label: 'Semua Sumber' },
  { value: 'fatwa_mui', label: 'Fatwa MUI' },
  { value: 'dsn_mui', label: 'DSN-MUI' },
  { value: 'kitab_kuning', label: 'Kitab Kuning' },
  { value: 'tafsir', label: 'Tafsir Kemenag' },
];

interface CommandBoxProps {
  value: string;
  onChange: (val: string) => void;
  sourceFilter: SourceFilter;
  onSourceFilterChange: (val: SourceFilter) => void;
  onSend: () => void;
  onStop?: () => void;
  isStreaming: boolean;
  showTopStrip?: boolean;
  compact?: boolean;
}

export const CommandBox: React.FC<CommandBoxProps> = ({
  value,
  onChange,
  sourceFilter,
  onSourceFilterChange,
  onSend,
  onStop,
  isStreaming,
  showTopStrip = true,
  compact = false,
}) => {
  const textareaRef = useRef<HTMLTextAreaElement | null>(null);
  const dropdownRef = useRef<HTMLDivElement | null>(null);
  const [menuOpen, setMenuOpen] = useState(false);

  useEffect(() => {
    const el = textareaRef.current;
    if (!el) return;
    el.style.height = 'auto';
    const maxH = compact ? 132 : 160;
    el.style.height = `${Math.min(el.scrollHeight, maxH)}px`;
  }, [value, compact]);

  useEffect(() => {
    const onDocClick = (e: MouseEvent) => {
      if (dropdownRef.current && !dropdownRef.current.contains(e.target as Node)) {
        setMenuOpen(false);
      }
    };
    const onEsc = (e: KeyboardEvent) => {
      if (e.key === 'Escape') setMenuOpen(false);
    };
    document.addEventListener('mousedown', onDocClick);
    document.addEventListener('keydown', onEsc);
    return () => {
      document.removeEventListener('mousedown', onDocClick);
      document.removeEventListener('keydown', onEsc);
    };
  }, []);

  const handleKeyDown = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      if (!isStreaming && value.trim()) {
        onSend();
      }
    }
  };

  const activeSourceLabel = SOURCE_OPTIONS.find((o) => o.value === sourceFilter)?.label || 'Semua Sumber';

  return (
    <div className="w-full rounded-[22px] border border-[#38BDF8]/20 bg-[#101823]/80 p-1.5 shadow-[0_20px_60px_rgba(0,0,0,0.55)] backdrop-blur-xl">
      {showTopStrip && (
        <div className="flex items-center gap-2 px-3.5 py-2 text-[12px] font-medium text-[#B6D4E6]">
          <Sparkles className="h-3.5 w-3.5 shrink-0 text-[#38BDF8]" />
          <span className="truncate">
            Didukung Analisis Fikih Generatif &bull; Fatwa MUI, DSN-MUI, Safinatun Najah, Fathul Qarib &amp; Tafsir
          </span>
        </div>
      )}

      <div className="rounded-[16px] border border-white/[0.06] bg-[#0B0F15] px-4 pt-3.5 pb-3">
        <textarea
          ref={textareaRef}
          rows={compact ? 1 : 2}
          value={value}
          onChange={(e) => onChange(e.target.value)}
          onKeyDown={handleKeyDown}
          placeholder="Tanyakan hukum ibadah, muamalah, atau dalil fikih..."
          aria-label="Masukkan pertanyaan fikih"
          className="w-full resize-none bg-transparent text-[14.5px] leading-relaxed text-[#F1F5F9] placeholder:text-[#667385] focus:outline-none"
        />

        <div className="mt-2.5 flex items-center justify-between gap-2">
          {/* Source Filter Dropdown Chip */}
          <div className="relative" ref={dropdownRef}>
            <button
              type="button"
              onClick={() => setMenuOpen((prev) => !prev)}
              aria-haspopup="listbox"
              aria-expanded={menuOpen}
              className="inline-flex h-[34px] items-center gap-1.5 rounded-full border border-white/[0.08] bg-[#141A24] px-3 text-[12px] font-medium text-[#CBD5E1] transition-colors hover:border-[#38BDF8]/35 hover:text-white"
            >
              <span>{activeSourceLabel}</span>
              <ChevronDown className="h-3.5 w-3.5 text-[#8B95A5]" />
            </button>

            {menuOpen && (
              <div
                role="listbox"
                className="absolute bottom-10 left-0 z-50 w-44 rounded-xl border border-white/[0.1] bg-[#111824]/95 p-1 shadow-2xl backdrop-blur-xl"
              >
                {SOURCE_OPTIONS.map((opt) => {
                  const selected = opt.value === sourceFilter;
                  return (
                    <button
                      key={opt.value}
                      type="button"
                      role="option"
                      aria-selected={selected}
                      onClick={() => {
                        onSourceFilterChange(opt.value);
                        setMenuOpen(false);
                      }}
                      className={`flex w-full items-center justify-between rounded-lg px-3 py-2 text-left text-[12.5px] transition-colors ${
                        selected
                          ? 'bg-[#22A7E0]/20 font-semibold text-[#7DD3FC]'
                          : 'text-[#CBD5E1] hover:bg-white/[0.06] hover:text-white'
                      }`}
                    >
                      <span>{opt.label}</span>
                    </button>
                  );
                })}
              </div>
            )}
          </div>

          {/* Circular Primary Send / Stop Button */}
          {isStreaming ? (
            <button
              type="button"
              onClick={onStop}
              title="Hentikan generasi"
              aria-label="Hentikan generasi"
              className="flex h-9 w-9 shrink-0 items-center justify-center rounded-full bg-[#1E293B] text-[#F8FAFC] ring-1 ring-white/15 transition-all hover:bg-[#334155] active:scale-95"
            >
              <Square className="h-3.5 w-3.5 fill-current" />
            </button>
          ) : (
            <button
              type="button"
              onClick={onSend}
              disabled={!value.trim()}
              title="Kirim pertanyaan"
              aria-label="Kirim pertanyaan"
              className={`flex h-9 w-9 shrink-0 items-center justify-center rounded-full transition-all duration-150 ${
                value.trim()
                  ? 'bg-[#22A7E0] text-white shadow-[0_0_16px_rgba(34,167,224,0.4)] hover:bg-[#38BDF8] active:scale-95'
                  : 'cursor-not-allowed bg-[#15202E] text-[#526074]'
              }`}
            >
              <ArrowUp className="h-[18px] w-[18px]" strokeWidth={2.4} />
            </button>
          )}
        </div>
      </div>
    </div>
  );
};
