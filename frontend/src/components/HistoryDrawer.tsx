import React, { useEffect, useMemo, useState } from 'react';
import { AnimatePresence, motion } from 'framer-motion';
import { Check, MessageSquare, Pencil, Pin, Plus, Search, Trash2, X } from 'lucide-react';
import { ChatSessionSummary } from '../types';

interface HistoryDrawerProps {
  open: boolean;
  pinnedOnly: boolean;
  sessions: ChatSessionSummary[];
  activeSessionId: string | null;
  searchQuery: string;
  onSearchChange: (q: string) => void;
  onSelectSession: (id: string) => void;
  onNewChat: () => void;
  onPinToggle: (id: string, nextPinned: boolean) => void;
  onRename: (id: string, title: string) => void;
  onDelete: (id: string) => void;
  onClose: () => void;
}

function groupByRecency(sessions: ChatSessionSummary[]): { label: string; items: ChatSessionSummary[] }[] {
  const now = new Date();
  const startToday = new Date(now.getFullYear(), now.getMonth(), now.getDate()).getTime();
  const startYesterday = startToday - 86400000;
  const start7Days = startToday - 7 * 86400000;

  const pinned: ChatSessionSummary[] = [];
  const today: ChatSessionSummary[] = [];
  const yesterday: ChatSessionSummary[] = [];
  const week: ChatSessionSummary[] = [];
  const older: ChatSessionSummary[] = [];

  for (const s of sessions) {
    if (s.is_pinned) {
      pinned.push(s);
      continue;
    }
    const ts = new Date(s.updated_at).getTime();
    if (ts >= startToday) today.push(s);
    else if (ts >= startYesterday) yesterday.push(s);
    else if (ts >= start7Days) week.push(s);
    else older.push(s);
  }

  return [
    { label: 'Disematkan', items: pinned },
    { label: 'Hari Ini', items: today },
    { label: 'Kemarin', items: yesterday },
    { label: '7 Hari Terakhir', items: week },
    { label: 'Sebelumnya', items: older },
  ].filter((g) => g.items.length > 0);
}

export const HistoryDrawer: React.FC<HistoryDrawerProps> = ({
  open,
  pinnedOnly,
  sessions,
  activeSessionId,
  searchQuery,
  onSearchChange,
  onSelectSession,
  onNewChat,
  onPinToggle,
  onRename,
  onDelete,
  onClose,
}) => {
  const [editingId, setEditingId] = useState<string | null>(null);
  const [editDraft, setEditDraft] = useState('');
  const [confirmDeleteId, setConfirmDeleteId] = useState<string | null>(null);

  useEffect(() => {
    if (!open) return;
    const onEsc = (e: KeyboardEvent) => {
      if (e.key === 'Escape') onClose();
    };
    document.addEventListener('keydown', onEsc);
    return () => document.removeEventListener('keydown', onEsc);
  }, [open, onClose]);

  const groups = useMemo(() => groupByRecency(sessions), [sessions]);

  const startEdit = (s: ChatSessionSummary) => {
    setConfirmDeleteId(null);
    setEditingId(s.id);
    setEditDraft(s.title);
  };

  const commitEdit = (id: string) => {
    const trimmed = editDraft.trim();
    if (trimmed) onRename(id, trimmed);
    setEditingId(null);
  };

  return (
    <AnimatePresence>
      {open && (
        <>
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            onClick={onClose}
            className="fixed inset-0 z-30 bg-black/45 sm:hidden"
          />

          <motion.aside
            initial={{ x: -300, opacity: 0.4 }}
            animate={{ x: 0, opacity: 1 }}
            exit={{ x: -300, opacity: 0 }}
            transition={{ duration: 0.22, ease: 'easeOut' }}
            aria-label="Riwayat Percakapan"
            className="fixed sm:relative left-0 top-0 z-40 flex h-full w-[290px] shrink-0 flex-col border-r border-white/[0.08] bg-[#0B1018]/92 backdrop-blur-xl"
          >
            <div className="flex items-center justify-between border-b border-white/[0.06] px-4 py-3.5">
              <h2 className="text-[14px] font-semibold text-[#F8FAFC]">
                {pinnedOnly ? 'Percakapan Disematkan' : 'Riwayat Percakapan'}
              </h2>
              <div className="flex items-center gap-1">
                <button
                  type="button"
                  onClick={onNewChat}
                  title="Percakapan Baru"
                  aria-label="Percakapan Baru"
                  className="flex h-8 w-8 items-center justify-center rounded-lg text-[#94A3B8] hover:bg-white/[0.06] hover:text-white"
                >
                  <Plus className="h-4 w-4" />
                </button>
                <button
                  type="button"
                  onClick={onClose}
                  title="Tutup panel"
                  aria-label="Tutup panel"
                  className="flex h-8 w-8 items-center justify-center rounded-lg text-[#94A3B8] hover:bg-white/[0.06] hover:text-white"
                >
                  <X className="h-4 w-4" />
                </button>
              </div>
            </div>

            <div className="px-3.5 py-3">
              <div className="flex items-center gap-2 rounded-xl border border-white/[0.08] bg-[#111824] px-3 py-2">
                <Search className="h-3.5 w-3.5 shrink-0 text-[#64748B]" />
                <input
                  type="text"
                  value={searchQuery}
                  onChange={(e) => onSearchChange(e.target.value)}
                  placeholder="Cari percakapan..."
                  aria-label="Cari percakapan"
                  className="w-full bg-transparent text-[13px] text-[#F1F5F9] placeholder:text-[#64748B] focus:outline-none"
                />
              </div>
            </div>

            <div className="flex-1 overflow-y-auto px-2.5 pb-4">
              {groups.length === 0 ? (
                <div className="flex flex-col items-center justify-center px-4 py-12 text-center">
                  <MessageSquare className="mb-2.5 h-7 w-7 text-[#475569]" />
                  <p className="text-[13px] font-medium text-[#94A3B8]">
                    {pinnedOnly ? 'Belum ada percakapan disematkan' : 'Belum ada riwayat tersimpan'}
                  </p>
                  <p className="mt-1 text-[12px] text-[#64748B]">
                    Mulai tanyakan hukum fikih, percakapan Anda tersimpan otomatis di sini.
                  </p>
                </div>
              ) : (
                groups.map((group) => (
                  <div key={group.label} className="mb-4">
                    <div className="px-2.5 pb-1.5 text-[11px] font-semibold uppercase tracking-wider text-[#64748B]">
                      {group.label}
                    </div>
                    <div className="flex flex-col gap-1">
                      {group.items.map((sess) => {
                        const isActive = sess.id === activeSessionId;
                        const isEditing = editingId === sess.id;
                        const isConfirming = confirmDeleteId === sess.id;

                        return (
                          <div
                            key={sess.id}
                            className={`group relative flex items-center justify-between rounded-xl px-2.5 py-2 transition-colors ${
                              isActive
                                ? 'bg-[#22A7E0]/15 text-[#F8FAFC] ring-1 ring-[#38BDF8]/30'
                                : 'text-[#CBD5E1] hover:bg-white/[0.05]'
                            }`}
                          >
                            {isEditing ? (
                              <div className="flex w-full items-center gap-1">
                                <input
                                  type="text"
                                  value={editDraft}
                                  onChange={(e) => setEditDraft(e.target.value)}
                                  onKeyDown={(e) => {
                                    if (e.key === 'Enter') commitEdit(sess.id);
                                    if (e.key === 'Escape') setEditingId(null);
                                  }}
                                  autoFocus
                                  className="min-w-0 flex-1 rounded-md border border-[#38BDF8]/40 bg-[#080B10] px-2 py-1 text-[12.5px] text-white focus:outline-none"
                                />
                                <button
                                  type="button"
                                  onClick={() => commitEdit(sess.id)}
                                  aria-label="Simpan nama"
                                  className="flex h-7 w-7 items-center justify-center rounded-md bg-[#22A7E0]/20 text-[#7DD3FC]"
                                >
                                  <Check className="h-3.5 w-3.5" />
                                </button>
                              </div>
                            ) : isConfirming ? (
                              <div className="flex w-full items-center justify-between gap-2 text-[12px]">
                                <span className="text-rose-300">Hapus chat ini?</span>
                                <div className="flex items-center gap-1">
                                  <button
                                    type="button"
                                    onClick={() => {
                                      onDelete(sess.id);
                                      setConfirmDeleteId(null);
                                    }}
                                    className="rounded-md bg-rose-500/20 px-2 py-1 text-[11.5px] font-semibold text-rose-200 hover:bg-rose-500/35"
                                  >
                                    Hapus
                                  </button>
                                  <button
                                    type="button"
                                    onClick={() => setConfirmDeleteId(null)}
                                    className="rounded-md bg-white/[0.06] px-2 py-1 text-[11.5px] text-[#CBD5E1]"
                                  >
                                    Batal
                                  </button>
                                </div>
                              </div>
                            ) : (
                              <>
                                <button
                                  type="button"
                                  onClick={() => onSelectSession(sess.id)}
                                  className="min-w-0 flex-1 truncate pr-2 text-left text-[13px] font-medium"
                                >
                                  {sess.title}
                                </button>
                                <div className="flex shrink-0 items-center gap-0.5 opacity-80 sm:opacity-0 sm:group-hover:opacity-100 transition-opacity">
                                  <button
                                    type="button"
                                    onClick={() => onPinToggle(sess.id, !sess.is_pinned)}
                                    title={sess.is_pinned ? 'Lepas sematan' : 'Sematkan'}
                                    aria-label={sess.is_pinned ? 'Lepas sematan' : 'Sematkan'}
                                    className={`flex h-7 w-7 items-center justify-center rounded-md hover:bg-white/[0.08] ${
                                      sess.is_pinned ? 'text-[#38BDF8]' : 'text-[#8E99A8]'
                                    }`}
                                  >
                                    <Pin className="h-3.5 w-3.5" />
                                  </button>
                                  <button
                                    type="button"
                                    onClick={() => startEdit(sess)}
                                    title="Ubah judul"
                                    aria-label="Ubah judul"
                                    className="flex h-7 w-7 items-center justify-center rounded-md text-[#8E99A8] hover:bg-white/[0.08] hover:text-white"
                                  >
                                    <Pencil className="h-3.5 w-3.5" />
                                  </button>
                                  <button
                                    type="button"
                                    onClick={() => setConfirmDeleteId(sess.id)}
                                    title="Hapus percakapan"
                                    aria-label="Hapus percakapan"
                                    className="flex h-7 w-7 items-center justify-center rounded-md text-[#8E99A8] hover:bg-rose-500/20 hover:text-rose-300"
                                  >
                                    <Trash2 className="h-3.5 w-3.5" />
                                  </button>
                                </div>
                              </>
                            )}
                          </div>
                        );
                      })}
                    </div>
                  </div>
                ))
              )}
            </div>
          </motion.aside>
        </>
      )}
    </AnimatePresence>
  );
};
