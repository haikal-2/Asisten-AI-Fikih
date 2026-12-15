import React, { useState } from 'react';
import { Bookmark, BookOpen, History, PanelLeftClose, PanelLeftOpen, Plus, Settings } from 'lucide-react';
import { FikihEmblem } from './FikihEmblem';

export type ActiveDrawer = 'none' | 'history' | 'pinned' | 'tabayyun';

interface SlimRailProps {
  activeDrawer: ActiveDrawer;
  isNewChat: boolean;
  citationCount: number;
  pinnedCount: number;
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
  pinnedCount,
  onNewChat,
  onToggleHistory,
  onTogglePinned,
  onToggleTabayyun,
  onOpenSettings,
}) => {
  const [expanded, setExpanded] = useState(false);

  const navItems = [
    {
      id: 'new',
      label: 'Chat Baru',
      tooltip: 'Mulai percakapan fikih baru',
      icon: Plus,
      active: isNewChat && activeDrawer === 'none',
      badge: 0,
      onClick: onNewChat,
    },
    {
      id: 'history',
      label: 'Riwayat',
      tooltip: 'Riwayat percakapan tersimpan',
      icon: History,
      active: activeDrawer === 'history',
      badge: 0,
      onClick: onToggleHistory,
    },
    {
      id: 'tabayyun',
      label: 'Rujukan',
      tooltip: 'Panel Rujukan Asli (Tabayyun)',
      icon: BookOpen,
      active: activeDrawer === 'tabayyun',
      badge: citationCount,
      onClick: onToggleTabayyun,
    },
    {
      id: 'pinned',
      label: 'Tersimpan',
      tooltip: 'Percakapan & dalil di-bookmark',
      icon: Bookmark,
      active: activeDrawer === 'pinned',
      badge: pinnedCount,
      onClick: onTogglePinned,
    },
  ];

  return (
    <>
      {/* Desktop Collapsible Slim Rail (68px collapsed -> 212px expanded) */}
      <aside
        aria-label="Navigasi Utama"
        className={`hidden sm:flex h-full shrink-0 flex-col justify-between border-r border-white/[0.06] bg-[#0A0E14]/92 py-4 backdrop-blur-md transition-[width] duration-200 z-30 ${
          expanded ? 'w-[212px] px-3' : 'w-[68px] items-center px-2'
        }`}
      >
        <div className={`flex flex-col gap-5 ${expanded ? 'w-full' : 'items-center'}`}>
          {/* Brand + Expand Toggle */}
          <div className={`flex items-center ${expanded ? 'justify-between px-1' : 'flex-col gap-3'}`}>
            <button
              type="button"
              onClick={onNewChat}
              title="FIKIH AI"
              className="flex items-center gap-2 text-left"
            >
              <FikihEmblem size={28} />
              {expanded && (
                <span className="text-[13px] font-bold tracking-[0.14em] text-[#F8FAFC]">FIKIH AI</span>
              )}
            </button>

            <button
              type="button"
              onClick={() => setExpanded((prev) => !prev)}
              title={expanded ? 'Ciutkan sidebar' : 'Lebarkan sidebar'}
              aria-label={expanded ? 'Ciutkan sidebar' : 'Lebarkan sidebar'}
              className="flex h-8 w-8 items-center justify-center rounded-lg text-[#8E99A8] transition-colors hover:bg-white/[0.06] hover:text-white"
            >
              {expanded ? <PanelLeftClose className="h-4 w-4" /> : <PanelLeftOpen className="h-4 w-4" />}
            </button>
          </div>

          <nav className={`flex flex-col gap-2 ${expanded ? 'w-full' : 'items-center'}`} aria-label="Menu Percakapan">
            {navItems.map((item) => {
              const Icon = item.icon;
              return (
                <div key={item.id} className={`group relative ${expanded ? 'w-full' : ''}`}>
                  <button
                    type="button"
                    onClick={item.onClick}
                    aria-label={item.label}
                    className={`relative flex items-center transition-all duration-150 ${
                      expanded
                        ? 'h-[42px] w-full justify-between rounded-xl px-3'
                        : 'h-[42px] w-[42px] justify-center rounded-full'
                    } ${
                      item.active
                        ? 'bg-[#22A7E0] text-white shadow-[0_0_18px_rgba(34,167,224,0.34)]'
                        : 'border border-white/[0.06] bg-[#121720] text-[#94A3B8] hover:bg-[#1A2230] hover:text-white'
                    }`}
                  >
                    <span className="flex items-center gap-2.5">
                      <Icon className="h-[18px] w-[18px] shrink-0" strokeWidth={1.9} />
                      {expanded && <span className="text-[13px] font-medium">{item.label}</span>}
                    </span>

                    {item.badge > 0 && (
                      <span
                        className={
                          expanded
                            ? 'flex h-5 min-w-[20px] items-center justify-center rounded-full bg-white/15 px-1.5 text-[11px] font-semibold'
                            : 'absolute -right-0.5 -top-0.5 flex h-4 min-w-[16px] items-center justify-center rounded-full bg-[#22A7E0] px-1 text-[10px] font-bold text-[#06131E]'
                        }
                      >
                        {item.badge}
                      </span>
                    )}
                  </button>

                  {/* Floating Tooltip when rail is collapsed */}
                  {!expanded && (
                    <span
                      role="tooltip"
                      className="pointer-events-none absolute left-[54px] top-1/2 z-50 -translate-y-1/2 whitespace-nowrap rounded-lg border border-white/10 bg-[#0F1622] px-2.5 py-1.5 text-[12px] font-medium text-[#F1F5F9] opacity-0 shadow-xl transition-opacity duration-150 group-hover:opacity-100"
                    >
                      {item.tooltip}
                    </span>
                  )}
                </div>
              );
            })}
          </nav>
        </div>

        {/* Bottom Utility Actions */}
        <div className={`flex flex-col gap-2.5 ${expanded ? 'w-full' : 'items-center'}`}>
          <div className={`group relative ${expanded ? 'w-full' : ''}`}>
            <button
              type="button"
              onClick={onOpenSettings}
              aria-label="Pengaturan"
              className={`flex items-center text-[#94A3B8] transition-colors hover:bg-[#141B26] hover:text-[#F8FAFC] ${
                expanded ? 'h-[40px] w-full gap-2.5 rounded-xl px-3' : 'h-[40px] w-[40px] justify-center rounded-full'
              }`}
            >
              <Settings className="h-[18px] w-[18px] shrink-0" strokeWidth={1.8} />
              {expanded && <span className="text-[13px] font-medium">Pengaturan</span>}
            </button>
            {!expanded && (
              <span
                role="tooltip"
                className="pointer-events-none absolute left-[54px] top-1/2 z-50 -translate-y-1/2 whitespace-nowrap rounded-lg border border-white/10 bg-[#0F1622] px-2.5 py-1.5 text-[12px] font-medium text-[#F1F5F9] opacity-0 shadow-xl transition-opacity duration-150 group-hover:opacity-100"
              >
                Pengaturan sumber &amp; rujukan
              </span>
            )}
          </div>

          <div
            title="Kelompok 10 — Teknik Informatika UIN Sunan Gunung Djati Bandung"
            className={`flex items-center gap-2.5 ${expanded ? 'px-1.5 pt-1' : 'justify-center'}`}
          >
            <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-full border border-[#38BDF8]/30 bg-gradient-to-br from-[#123A4E] to-[#172132] text-[11px] font-bold tracking-wide text-[#E2E8F0] select-none">
              K10
            </div>
            {expanded && (
              <div className="min-w-0 leading-tight">
                <p className="truncate text-[12px] font-semibold text-[#E2E8F0]">Kelompok 10</p>
                <p className="truncate text-[10.5px] text-[#8E99A8]">UIN SGD Bandung</p>
              </div>
            )}
          </div>
        </div>
      </aside>

      {/* Mobile Compact Top Bar (< 640px) */}
      <header className="flex sm:hidden items-center justify-between border-b border-white/[0.06] bg-[#0A0E14]/95 px-3.5 py-2.5 backdrop-blur-md z-30 shrink-0">
        <button type="button" onClick={onNewChat} className="flex items-center gap-2">
          <FikihEmblem size={24} />
          <span className="text-[13px] font-bold tracking-[0.14em] text-[#F8FAFC]">FIKIH AI</span>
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
            {citationCount > 0 && <span className="absolute right-1 top-1 h-2 w-2 rounded-full bg-[#38BDF8]" />}
          </button>
          <button
            type="button"
            onClick={onTogglePinned}
            aria-label="Tersimpan"
            className={`flex h-10 w-10 items-center justify-center rounded-full ${
              activeDrawer === 'pinned' ? 'bg-[#22A7E0] text-white' : 'bg-[#121720] text-[#CBD5E1]'
            }`}
          >
            <Bookmark className="h-4 w-4" />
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
