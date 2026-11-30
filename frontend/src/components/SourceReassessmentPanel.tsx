import { useEffect, useState } from 'react';
import { governanceRequest } from '../api/client';
import { useAuth } from '../context/AuthContext';

type Review = { id: number; sighting_id: number; recorded_at: string; basis_digest: string; stale: boolean; status: string;
  snapshot: { basis: { source: string; revision: number }; original: { plate_number?: string; timestamp?: string; status?: string; decision_reason?: string };
    candidate: { status: string; decision_reason?: string }; later_changes: { kind: string; external_id: string; learned_at: string; exported_at: string; before: Record<string, unknown>; after: Record<string, unknown> }[] };
  review?: { actor: string; notes: string; at: string } | null };

export function SourceReassessmentPanel() {
  const { user } = useAuth();
  const canReview = user?.role === 'Administrator' || user?.role === 'Supervisory Officer';
  const [data, setData] = useState<{ total: number; items: Review[] }>({ total: 0, items: [] });
  const [pending, setPending] = useState(true);
  const [offset, setOffset] = useState(0);
  const [refresh, setRefresh] = useState(0);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const [notes, setNotes] = useState<Record<number, string>>({});
  const [history, setHistory] = useState<Record<number, Review[]>>({});
  useEffect(() => {
    let active = true;
    governanceRequest<{ total: number; items: Review[] }>(`source-reassessments?pending=${pending}&offset=${offset}&limit=10`)
      .then(result => { if (active) { setData(result); setError(''); } }).catch(e => { if (active) setError(e.message); });
    return () => { active = false; };
  }, [refresh, pending, offset]);
  const decide = async (row: Review, decision: string) => {
    setBusy(true); setError('');
    try {
      await governanceRequest(`source-reassessments/${row.id}/review`, 'POST', { basis_digest: row.basis_digest, decision, notes: notes[row.id] || '' });
      setRefresh(value => value + 1); setHistory({});
    } catch (e) { setError(e instanceof Error ? e.message : 'Review failed'); }
    finally { setBusy(false); }
  };
  const showHistory = async (id: number) => {
    try { const rows = await governanceRequest<Review[]>(`source-reassessments/history/${id}`); setHistory(old => ({ ...old, [id]: rows })); }
    catch (e) { setError(e instanceof Error ? e.message : 'Could not load history'); }
  };
  return <section className="rounded-xl border border-slate-700 p-4 space-y-3">
    <h2 className="font-semibold">Authorization source changes</h2>
    <p className="text-sm text-slate-400">Compare the original observation with a historical recheck and later source changes. Keeping the original requires supporting reasons. Requesting correction keeps formal action blocked until a new source review resolves it. Neither action rewrites the observation or an issued document.</p>
    <label className="text-sm"><input type="checkbox" checked={pending} onChange={e => { setPending(e.target.checked); setOffset(0); }} /> Unresolved only</label>
    <button className="border rounded px-3 py-1 ml-3" onClick={() => setRefresh(v => v + 1)}>Refresh</button>
    {error && <p role="alert" className="text-red-300">{error}</p>}
    <p className="text-xs">{data.total} observations</p>
    {data.items.map(row => <article className="border border-slate-700 p-3 rounded space-y-2" key={row.id}>
      <h3>{row.snapshot.original.plate_number || 'Unknown plate'} / observation {row.sighting_id} / {row.status}{row.stale ? ' (superseded basis)' : ''}</h3>
      <p className="text-xs">{row.snapshot.basis.source}, revision {row.snapshot.basis.revision}. Observed: {row.snapshot.original.timestamp || 'Unknown'}. Rechecked: {row.recorded_at}</p>
      <div className="grid sm:grid-cols-2 gap-3 text-sm"><p>Original: {row.snapshot.original.status}<br />{row.snapshot.original.decision_reason}</p><p>Historical recheck: {row.snapshot.candidate.status}<br />{row.snapshot.candidate.decision_reason}</p></div>
      <details><summary className="cursor-pointer">Later source changes ({row.snapshot.later_changes.length})</summary>
        {row.snapshot.later_changes.map((change, i) => <div key={i} className="text-xs p-2 border-b border-slate-700"><p>{change.kind}: {change.external_id}. Exported {change.exported_at}; learned {change.learned_at}</p><p className="break-words">Before: {JSON.stringify(change.before)}</p><p className="break-words">After: {JSON.stringify(change.after)}</p></div>)}
      </details>
      {row.review && <p className="text-xs">{row.review.actor}: {row.review.notes} ({row.review.at})</p>}
      {canReview && !row.stale && !row.review && <div className="space-y-2"><textarea className="w-full bg-slate-950 border rounded p-2 text-sm" aria-label="Evidence and reasons for source review" placeholder="Describe supporting evidence and reasons (at least 20 characters)" value={notes[row.id] || ''} onChange={e => setNotes({ ...notes, [row.id]: e.target.value })} maxLength={2000} />
        <button className="border rounded px-3 py-1 mr-2" disabled={busy || (notes[row.id] || '').trim().length < 20} onClick={() => void decide(row, 'KEEP_ORIGINAL')}>Keep original decision</button>
        <button className="border rounded px-3 py-1" disabled={busy || (notes[row.id] || '').trim().length < 20} onClick={() => void decide(row, 'REQUEST_CORRECTION')}>Request source correction</button>
      </div>}
      <button className="text-xs underline" onClick={() => void showHistory(row.sighting_id)}>Show review history</button>
      {history[row.sighting_id]?.map(item => <p className="text-xs" key={item.id}>Revision {item.snapshot.basis.revision}: {item.status}, {item.recorded_at}. {item.review?.notes}</p>)}
    </article>)}
    <button className="border rounded px-3 py-1 mr-2" disabled={offset === 0} onClick={() => setOffset(v => Math.max(0, v - 10))}>Previous</button>
    <button className="border rounded px-3 py-1" disabled={offset + 10 >= data.total} onClick={() => setOffset(v => v + 10)}>Next</button>
  </section>;
}
