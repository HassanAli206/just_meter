import React, { useEffect, useState } from 'react';
import { acknowledgeSupervisoryAlert, fetchSupervisoryAlerts, retrySupervisoryAlert, SupervisoryAlert } from '../api/client';
import { useAuth } from '../context/AuthContext';

const statuses = ['ALL', 'QUEUED', 'SENDING', 'SENT', 'RETRY', 'BLOCKED', 'UNCERTAIN', 'SUPPRESSED'];

export const SupervisoryAlertsPanel: React.FC = () => {
  const { user } = useAuth();
  const [items, setItems] = useState<SupervisoryAlert[]>([]);
  const [status, setStatus] = useState('ALL');
  const [busy, setBusy] = useState<number | null>(null);
  const [error, setError] = useState('');
  const [notice, setNotice] = useState('');
  const [retryNote, setRetryNote] = useState('Reviewed recipient and SMTP configuration');

  useEffect(() => {
    let active = true;
    const load = async () => {
      try {
        const rows = await fetchSupervisoryAlerts(status);
        if (active) { setItems(rows); setError(''); }
      } catch (err) { if (active) setError(err instanceof Error ? err.message : 'Could not load alerts'); }
    };
    void load();
    const timer = window.setInterval(load, 30000);
    return () => { active = false; window.clearInterval(timer); };
  }, [status]);

  const action = async (id: number, kind: 'acknowledge' | 'retry') => {
    setBusy(id); setError(''); setNotice('');
    try {
      const updated = kind === 'acknowledge' ? await acknowledgeSupervisoryAlert(id)
        : await retrySupervisoryAlert(id, retryNote.trim());
      setItems(current => current.map(item => item.id === id ? updated : item));
      setNotice(kind === 'acknowledge' ? 'Alert acknowledgment recorded.' : 'Alert queued for another attempt.');
    } catch (err) { setError(err instanceof Error ? err.message : 'Could not update alert'); }
    finally { setBusy(null); }
  };

  return <section className="rounded-xl border border-slate-800 bg-slate-900/70 p-4 sm:p-5">
    <div className="flex flex-wrap items-center justify-between gap-2">
      <div><h2 className="font-semibold">Supervisory delivery and acknowledgment</h2>
        <p className="mt-1 text-xs text-slate-400">Confirmed High/Critical observations enter this queue. Email acceptance and officer acknowledgment are separate records.</p></div>
      <select aria-label="Alert delivery status" value={status} onChange={event => setStatus(event.target.value)} className="glass-input w-auto text-xs">
        {statuses.map(value => <option key={value} value={value}>{value === 'ALL' ? 'All statuses' : value.replace(/_/g, ' ').toLowerCase()}</option>)}
      </select>
    </div>
    {error && <p role="alert" className="mt-3 text-sm text-rose-300">{error}</p>}
    {notice && <p role="status" className="mt-3 text-sm text-emerald-300">{notice}</p>}
    {user?.role === 'Administrator' && <label className="mt-3 block text-xs text-slate-400">Reason for retry after checking configuration
      <input className="glass-input mt-1 w-full text-sm" value={retryNote} onChange={event => setRetryNote(event.target.value)} maxLength={500} />
    </label>}
    <div className="mt-3 max-h-96 space-y-2 overflow-y-auto">
      {!items.length && <p className="text-sm text-slate-400">No supervisory alerts in this selection.</p>}
      {items.map(item => <article key={item.id} className="rounded-lg border border-slate-800 bg-slate-950/50 p-3 text-xs">
        <div className="flex flex-wrap justify-between gap-2"><strong className="text-sky-200">{item.plate_number} · {item.risk_level} ({item.risk_score}/100)</strong>
          <span className="font-semibold text-amber-200">{item.status}</span></div>
        <p className="mt-1 text-slate-400">{item.department} · {new Date(item.observed_at).toLocaleString('en-GB', { timeZone: 'Asia/Karachi' })} PKT · {item.violation_criteria.replace(/\|/g, ', ')}</p>
        <p className="mt-1 text-slate-400">Email: {item.recipient_email || 'waiting for a department supervisor'} · Attempts: {item.attempts}</p>
        {item.sent_at && <p className="mt-1 text-emerald-300">Provider accepted: {new Date(item.sent_at).toLocaleString('en-GB', { timeZone: 'Asia/Karachi' })} PKT</p>}
        {item.acknowledged_at && <p className="mt-1 text-emerald-300">Acknowledged by {item.acknowledged_by}</p>}
        {item.last_error && <p className="mt-1 text-amber-300">{item.last_error}</p>}
        <div className="mt-2 flex flex-wrap gap-2">
          {!item.acknowledged_at && !item.superseded_at && <button className="rounded border border-sky-700 px-2 py-1 text-sky-300 disabled:opacity-50" disabled={busy !== null}
            onClick={() => void action(item.id, 'acknowledge')}>Acknowledge</button>}
          {user?.role === 'Administrator' && ['BLOCKED', 'RETRY'].includes(item.status) && !item.superseded_at &&
            <button className="rounded border border-amber-700 px-2 py-1 text-amber-300 disabled:opacity-50" disabled={busy !== null || retryNote.trim().length < 10}
              onClick={() => void action(item.id, 'retry')}>Retry</button>}
        </div>
      </article>)}
    </div>
    <p className="mt-3 text-xs text-slate-500">UNCERTAIN means the worker stopped or the provider outcome was unclear; check provider logs before any manual action. Alerts are review requests and do not issue a challan.</p>
  </section>;
};
