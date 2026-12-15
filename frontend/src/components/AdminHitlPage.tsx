import React, { useEffect, useState } from 'react';
import { ArrowLeft, CheckCircle2, Flag, ShieldCheck } from 'lucide-react';
import { fetchHitlQueue, verifyHitlRecord } from '../api/client';
import { HITLRecord } from '../types';

/**
 * Hidden admin route (/admin/hitl) strictly accessible by direct URL for lecturer/grading audit demos.
 * Never linked or surfaced on the end-user chat interface.
 */
export const AdminHitlPage: React.FC = () => {
  const [records, setRecords] = useState<HITLRecord[]>([]);
  const [statusFilter, setStatusFilter] = useState('semua');
  const [reviewer, setReviewer] = useState('Nazwa Kholifah');
  const [notesMap, setNotesMap] = useState<Record<string, string>>({});
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const loadQueue = async (filterVal: string) => {
    setLoading(true);
    setError(null);
    try {
      const data = await fetchHitlQueue(filterVal);
      setRecords(data);
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Gagal memuat antrean HITL');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadQueue(statusFilter);
  }, [statusFilter]);

  const handleDecision = async (id: string, decision: 'verified' | 'flagged') => {
    try {
      await verifyHitlRecord({
        interaction_id: id,
        reviewer_name: reviewer.trim() || 'Sharia Analyst',
        decision,
        notes: notesMap[id] || '',
      });
      await loadQueue(statusFilter);
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Gagal menyimpan audit');
    }
  };

  return (
    <div className="fikih-canvas-bg min-h-screen px-4 py-8 text-[#F8FAFC] sm:px-8">
      <div className="mx-auto max-w-4xl">
        <div className="mb-6 flex flex-wrap items-center justify-between gap-3">
          <div>
            <div className="flex items-center gap-2 text-[#38BDF8]">
              <ShieldCheck className="h-5 w-5" />
              <span className="text-xs font-semibold uppercase tracking-wider">Internal Audit Route</span>
            </div>
            <h1 className="mt-1 text-2xl font-bold">Panel Audit Human-in-the-Loop (HITL)</h1>
          </div>
          <a
            href="/"
            className="inline-flex items-center gap-1.5 rounded-full border border-white/10 bg-[#111824] px-3.5 py-2 text-xs font-medium text-[#CBD5E1] hover:text-white"
          >
            <ArrowLeft className="h-3.5 w-3.5" />
            <span>Kembali ke Chat</span>
          </a>
        </div>

        <div className="mb-6 grid grid-cols-1 gap-3 sm:grid-cols-2">
          <input
            type="text"
            value={reviewer}
            onChange={(e) => setReviewer(e.target.value)}
            placeholder="Nama Peninjau (Sharia Analyst)"
            className="rounded-xl border border-white/10 bg-[#0E141E] px-3.5 py-2.5 text-sm text-white focus:outline-none"
          />
          <select
            value={statusFilter}
            onChange={(e) => setStatusFilter(e.target.value)}
            className="rounded-xl border border-white/10 bg-[#0E141E] px-3.5 py-2.5 text-sm text-white focus:outline-none"
          >
            <option value="semua">Semua Status</option>
            <option value="pending_hitl">Pending HITL</option>
            <option value="verified">Verified</option>
            <option value="flagged">Flagged</option>
          </select>
        </div>

        {error && (
          <div className="mb-4 rounded-xl border border-rose-500/30 bg-rose-950/40 p-3 text-sm text-rose-200">
            {error}
          </div>
        )}

        {loading ? (
          <p className="text-sm text-[#94A3B8]">Memuat antrean audit...</p>
        ) : records.length === 0 ? (
          <p className="text-sm text-[#94A3B8]">Belum ada interaksi pada filter ini.</p>
        ) : (
          <div className="space-y-4">
            {records.slice(0, 20).map((rec) => (
              <div
                key={rec.interaction_id}
                className="rounded-2xl border border-white/[0.08] bg-[#101722]/85 p-4 backdrop-blur-md"
              >
                <div className="mb-2 flex flex-wrap items-center gap-2 text-xs">
                  <span
                    className={`rounded-full px-2.5 py-0.5 font-semibold ${
                      rec.verification_status === 'verified'
                        ? 'bg-emerald-500/20 text-emerald-300'
                        : rec.verification_status === 'flagged'
                          ? 'bg-rose-500/20 text-rose-300'
                          : 'bg-amber-500/20 text-amber-300'
                    }`}
                  >
                    {rec.verification_status.toUpperCase()}
                  </span>
                  <span className="text-[#8E99A8]">{rec.interaction_id}</span>
                  {rec.reviewer_name && <span className="text-[#7DD3FC]">Peninjau: {rec.reviewer_name}</span>}
                </div>

                <p className="text-sm font-semibold text-white">{rec.question}</p>
                <p className="mt-1.5 line-clamp-4 text-xs leading-relaxed text-[#CBD5E1]">{rec.answer}</p>

                <div className="mt-3 flex flex-wrap items-center gap-2">
                  <input
                    type="text"
                    value={notesMap[rec.interaction_id] ?? rec.reviewer_notes ?? ''}
                    onChange={(e) => setNotesMap((m) => ({ ...m, [rec.interaction_id]: e.target.value }))}
                    placeholder="Catatan koreksi / verifikasi..."
                    className="min-w-[200px] flex-1 rounded-lg border border-white/10 bg-[#080B10] px-3 py-1.5 text-xs text-white focus:outline-none"
                  />
                  <button
                    type="button"
                    onClick={() => handleDecision(rec.interaction_id, 'verified')}
                    className="inline-flex items-center gap-1.5 rounded-lg bg-[#22A7E0] px-3 py-1.5 text-xs font-semibold text-white hover:bg-[#38BDF8]"
                  >
                    <CheckCircle2 className="h-3.5 w-3.5" />
                    <span>Approve</span>
                  </button>
                  <button
                    type="button"
                    onClick={() => handleDecision(rec.interaction_id, 'flagged')}
                    className="inline-flex items-center gap-1.5 rounded-lg border border-rose-500/35 bg-rose-500/15 px-3 py-1.5 text-xs font-semibold text-rose-200 hover:bg-rose-500/25"
                  >
                    <Flag className="h-3.5 w-3.5" />
                    <span>Flag</span>
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};
