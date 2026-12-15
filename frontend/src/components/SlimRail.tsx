import React from 'react';
import { Bookmark, BookOpen, History, Plus, Settings } from 'lucide-react';

export type ActiveDrawer = 'none' | 'history' | 'pinned' | 'tabayyun';

interface SlimRailProps {
  activeDrawer: ActiveDrawer;
  isNewChat: boolean;
  citationCount: number;
  onNewChat: () => void;
  onToggleHistory: () => void;
  onTogglePinned: () => void;
  onToggleTabayyun: () => void;
  onOpenSettings: () => void;
}

export const SlimRail: React.FC<SlimRailProps> = ({
  activeDrawer,
  isNewChat,
  citationCount,
  onNewChat,
  onToggleHistory,
  onTogglePinned,
  onToggleTabayyun,
  onOpenSettings,
}) => {
  const navBtn = (active: boolean) =>
    [
      'relative flex h-[42px] w-[42px] items-center justify-center rounded-full transition-all duration-200',
      active
        ? 'bg-[#22A7E0] text-white shadow-[0_0_20px_rgba(34,167,224,0.38)]'
        : 'bg-[#121720] text-[#8B95A5] border border-white/[0.06] hover:bg-[#1A2230] hover:text-white',
    ].join(' ');

  return (
    <>
      {/* Desktop Slim Icon Rail (68px, faithful to reference) */}
      <aside
        aria-label="Navigasi Utama"
        className="hidden sm:flex h-full w-[68px] shrink-0 flex-col items-center justify-between border-r border-white/[0.06] bg-[#0A0E14]/90 py-5 backdrop-blur-md z-30"
      >
        <div className="flex flex-col items-center gap-6">
          <button
            type="button"
            onClick={onNewChat}
            title="FIKIH AI — Percakapan Baru"
            className="text-[13px] font-bold tracking-[0.16em] text-[#F8FAFC] hover:text-[#38BDF8] transition-colors"
          >
            FIKIH
          </button>

          <nav className="flex flex-col items-center gap-3" aria-label="Menu Percakapan">
            <button
              type="button"
              onClick={onNewChat}
              title="Percakapan Baru"
              aria-label="Percakapan Baru"
              className={navBtn(isNewChat && activeDrawer === 'none')}
            >
              <Plus className="h-[18px] w-[18px]" strokeWidth={2.2} />
            </button>

            <button
              type="button"
              onClick={onToggleHistory}
              title="Riwayat Percakapan"
              aria-label="Riwayat Percakapan"
              className={navBtn(activeDrawer === 'history')}
            >
              <History className="h-[18px] w-[18px]" strokeWidth={1.9} />
            </button>

            <button
              type="button"
              onClick={onToggleTabayyun}
              title="Pustaka Rujukan (Tabayyun)"
              aria-label="Pustaka Rujukan (Tabayyun)"
              className={navBtn(activeDrawer === 'tabayyun')}
            >
              <BookOpen className="h-[18px] w-[18px]" strokeWidth={1.9} />
              {citationCount > 0 && activeDrawer !== 'tabayyun' && (
                <span className="absolute -right-0.5 -top-0.5 flex h-4 min-w-[16px] items-center justify-center rounded-full bg-[#22A7E0] px-1 text-[10px] font-bold text-[#06131E]">
                  {citationCount}
                </span>
              )}
            </button>

            <button
              type="button"
              onClick={onTogglePinned}
              title="Percakapan Disematkan"
              aria-label="Percakapan Disematkan"
              className={navBtn(activeDrawer === 'pinned')}
            >
              <Bookmark className="h-[18px] w-[18px]" strokeWidth={1.9} />
            </button>
          </nav>
        </div>

        <div className="flex flex-col items-center gap-3.5">
          <button
            type="button"
            onClick={onOpenSettings}
            title="Pengaturan"
            aria-label="Pengaturan"
            className="flex h-[38px] w-[38px] items-center justify-center rounded-full text-[#7C8798] hover:bg-[#141B26] hover:text-[#F8FAFC] transition-colors"
          >
            <Settings className="h-[18px] w-[18px]" strokeWidth={1.8} />
          </button>

          <div
            title="Kelompok 10 — Teknik Informatika UIN Sunan Gunung Djati Bandung"
            className="flex h-9 w-9 items-center justify-center rounded-full border border-[#38BDF8]/30 bg-gradient-to-br from-[#123A4E] to-[#172132] text-[11px] font-bold tracking-wide text-[#E2E8F0] select-none"
          >
            K10
          </div>
        </div>
      </aside>

      {/* Mobile Compact Top Bar (< 640px) */}
      <header className="flex sm:hidden items-center justify-between border-b border-white/[0.06] bg-[#0A0E14]/95 px-3.5 py-2.5 backdrop-blur-md z-30 shrink-0">
        <button
          type="button"
          onClick={onNewChat}
          className="text-[13px] font-bold tracking-[0.16em] text-[#F8FAFC]"
        >
          FIKIH AI
        </button>
        <div className="flex items-center gap-1.5">
          <button
            type="button"
            onClick={onNewChat}
            aria-label="Percakapan Baru"
            className="flex h-10 w-10 items-center justify-center rounded-full bg-[#121720] text-[#CBD5E1]"
          >
            <Plus className="h-4 w-4" />
          </button>
          <button
            type="button"
            onClick={onToggleHistory}
            aria-label="Riwayat Percakapan"
            className={`flex h-10 w-10 items-center justify-center rounded-full ${
              activeDrawer === 'history' ? 'bg-[#22A7E0] text-white' : 'bg-[#121720] text-[#CBD5E1]'
            }`}
          >
            <History className="h-4 w-4" />
          </button>
          <button
            type="button"
            onClick={onToggleTabayyun}
            aria-label="Rujukan Tabayyun"
            className={`relative flex h-10 w-10 items-center justify-center rounded-full ${
              activeDrawer === 'tabayyun' ? 'bg-[#22A7E0] text-white' : 'bg-[#121720] text-[#CBD5E1]'
            }`}
          >
            <BookOpen className="h-4 w-4" />
            {citationCount > 0 && (
              <span className="absolute right-0.5 top-0.5 h-2 w-2 rounded-full bg-[#38BDF8]" />
            )}
          </button>
          <button
            type="button"
            onClick={onOpenSettings}
            aria-label="Pengaturan"
            className="flex h-10 w-10 items-center justify-center rounded-full bg-[#121720] text-[#CBD5E1]"
          >
            <Settings className="h-4 w-4" />
          </button>
        </div>
      </header>
    </>
  );
};
