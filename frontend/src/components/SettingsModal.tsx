import React, { useEffect } from 'react';
import { AnimatePresence, motion } from 'framer-motion';
import { X } from 'lucide-react';
import { SourceFilter } from '../types';

interface SettingsModalProps {
  open: boolean;
  sourceFilter: SourceFilter;
  onSourceFilterChange: (val: SourceFilter) => void;
  useSeed: boolean;
  onUseSeedChange: (val: boolean) => void;
  seedValue: number;
  onSeedValueChange: (val: number) => void;
  onClose: () => void;
}

export const SettingsModal: React.FC<SettingsModalProps> = ({
  open,
  sourceFilter,
  onSourceFilterChange,
  useSeed,
  onUseSeedChange,
  seedValue,
  onSeedValueChange,
  onClose,
}) => {
  useEffect(() => {
    if (!open) return;
    const onEsc = (e: KeyboardEvent) => {
      if (e.key === 'Escape') onClose();
    };
    document.addEventListener('keydown', onEsc);
    return () => document.removeEventListener('keydown', onEsc);
  }, [open, onClose]);

  return (
    <AnimatePresence>
      {open && (
        <div
          role="dialog"
          aria-modal="true"
          aria-label="Pengaturan Asisten Fikih"
          className="fixed inset-0 z-50 flex items-center justify-center p-4"
        >
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            onClick={onClose}
            className="fixed inset-0 bg-black/60 backdrop-blur-sm"
          />

          <motion.div
            initial={{ opacity: 0, scale: 0.96, y: 8 }}
            animate={{ opacity: 1, scale: 1, y: 0 }}
            exit={{ opacity: 0, scale: 0.96, y: 8 }}
            transition={{ duration: 0.18 }}
            className="relative z-10 w-full max-w-md rounded-2xl border border-white/[0.1] bg-[#0F1622]/95 p-5 shadow-2xl backdrop-blur-xl"
          >
            <div className="mb-4 flex items-center justify-between">
              <h2 className="text-[16px] font-semibold text-[#F8FAFC]">Pengaturan</h2>
              <button
                type="button"
                onClick={onClose}
                aria-label="Tutup pengaturan"
                className="flex h-8 w-8 items-center justify-center rounded-lg text-[#94A3B8] hover:bg-white/[0.06] hover:text-white"
              >
                <X className="h-4 w-4" />
              </button>
            </div>

            <div className="space-y-4">
              <div>
                <label className="mb-1.5 block text-[13px] font-medium text-[#CBD5E1]">
                  Filter Sumber Rujukan Default
                </label>
                <select
                  value={sourceFilter}
                  onChange={(e) => onSourceFilterChange(e.target.value as SourceFilter)}
                  className="w-full rounded-xl border border-white/[0.1] bg-[#0B0F15] px-3 py-2.5 text-[13.5px] text-[#F8FAFC] focus:border-[#38BDF8]/50 focus:outline-none"
                >
                  <option value="semua">Semua Sumber (Disarankan)</option>
                  <option value="fatwa_mui">Fatwa MUI</option>
                  <option value="dsn_mui">Fatwa DSN-MUI</option>
                  <option value="kitab_kuning">Kitab Kuning (Safinatun Najah &amp; Fathul Qarib)</option>
                  <option value="tafsir">Tafsir Kemenag RI</option>
                </select>
              </div>

              <div className="rounded-xl border border-white/[0.07] bg-[#0B0F15]/80 p-3.5">
                <div className="flex items-center justify-between gap-3">
                  <div>
                    <p className="text-[13px] font-medium text-[#F1F5F9]">Mode Seed Reproduktif</p>
                    <p className="mt-0.5 text-[11.5px] text-[#8E99A8]">
                      Aktifkan saat pengujian ilmiah agar keluaran LLM lebih konsisten.
                    </p>
                  </div>
                  <button
                    type="button"
                    role="switch"
                    aria-checked={useSeed}
                    onClick={() => onUseSeedChange(!useSeed)}
                    className={`relative inline-flex h-6 w-11 shrink-0 items-center rounded-full transition-colors ${
                      useSeed ? 'bg-[#22A7E0]' : 'bg-[#1E293B]'
                    }`}
                  >
                    <span
                      className={`inline-block h-4 w-4 transform rounded-full bg-white transition-transform ${
                        useSeed ? 'translate-x-6' : 'translate-x-1'
                      }`}
                    />
                  </button>
                </div>

                {useSeed && (
                  <div className="mt-3">
                    <label className="mb-1 block text-[12px] text-[#94A3B8]">Nilai Seed (Integer)</label>
                    <input
                      type="number"
                      value={seedValue}
                      onChange={(e) => onSeedValueChange(Number(e.target.value) || 42)}
                      className="w-full rounded-lg border border-white/[0.1] bg-[#111824] px-3 py-1.5 text-[13px] text-[#F8FAFC] focus:outline-none"
                    />
                  </div>
                )}
              </div>

              <p className="pt-1 text-[11.5px] leading-relaxed text-[#64748B]">
                Asisten AI Fikih Terbimbing V2 &bull; Kelompok 10, Teknik Informatika UIN Sunan Gunung Djati Bandung.
              </p>
            </div>
          </motion.div>
        </div>
      )}
    </AnimatePresence>
  );
};
