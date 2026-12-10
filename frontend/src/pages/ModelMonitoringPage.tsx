import { useEffect, useState } from 'react';
import { Activity, RefreshCw, ScanLine } from 'lucide-react';
import { fetchModelMonitoring, ModelMonitoringSnapshot } from '../api/client';

const percent = (value: number | null) => value === null ? '—' : `${(value * 100).toFixed(1)}%`;

export function ModelMonitoringPage() {
  const [days, setDays] = useState(30);
  const [cameraId, setCameraId] = useState('');
  const [knownCameras, setKnownCameras] = useState<string[]>([]);
  const [data, setData] = useState<ModelMonitoringSnapshot | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const load = async () => {
    setLoading(true);
    setError('');
    try {
      const result = await fetchModelMonitoring(days, cameraId);
      setData(result);
      setKnownCameras(previous => [...new Set([...previous, ...result.cameras.map(row => row.camera_id)])].sort());
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Could not load model monitoring');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { void load(); }, [days, cameraId]);

  const recognition = data?.recognitions;
  const maxBand = Math.max(1, ...(recognition?.confidence.bands.map(band => band.count) || []));
  const status = recognition?.review_status || {};
  const metrics = [
    { label: 'Analyzed frames', value: data?.detection.frames ?? '—', note: 'Vehicle detector inputs' },
    { label: 'Vehicle boxes', value: data?.detection.vehicle_boxes ?? '—', note: 'Detections, including repeat frames' },
    { label: 'Plate candidates', value: recognition?.count ?? '—', note: 'OCR outputs in selected window' },
    { label: 'Mean OCR confidence', value: percent(recognition?.confidence.mean ?? null), note: 'Model score, not accuracy' },
  ];

  return <section className="mx-auto w-full max-w-7xl space-y-5 p-4 sm:p-6">
    <div className="flex flex-wrap items-start justify-between gap-3">
      <div>
        <h1 className="flex items-center gap-2 text-2xl font-bold text-white"><Activity className="text-sky-400" size={25} /> Model quality</h1>
        <p className="mt-1 max-w-3xl text-sm text-slate-400">Operational counts from stored detections and ANPR reviews. Confidence describes the model's score; it does not establish recognition accuracy.</p>
      </div>
      <button type="button" onClick={() => void load()} disabled={loading} className="inline-flex items-center gap-2 rounded-lg border border-slate-700 bg-slate-900 px-3 py-2 text-sm text-slate-200 hover:bg-slate-800 disabled:opacity-50"><RefreshCw size={15} className={loading ? 'animate-spin' : ''} /> Refresh</button>
    </div>

    <div className="flex flex-wrap gap-3 rounded-xl border border-slate-800 bg-slate-900/50 p-4">
      <label className="grid gap-1 text-xs font-medium text-slate-400">Period
        <select value={days} onChange={event => setDays(Number(event.target.value))} className="min-w-32 rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-white">
          <option value={7}>Last 7 days</option><option value={30}>Last 30 days</option><option value={90}>Last 90 days</option>
        </select>
      </label>
      <label className="grid gap-1 text-xs font-medium text-slate-400">Camera
        <select value={cameraId} onChange={event => setCameraId(event.target.value)} className="min-w-44 rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-white">
          <option value="">All cameras</option>{knownCameras.map(id => <option key={id} value={id}>{id}</option>)}
        </select>
      </label>
      {data && <span className="self-end pb-2 text-xs text-slate-500">Window ends {new Date(data.window_end).toLocaleString('en-PK', { timeZone: 'Asia/Karachi' })}</span>}
    </div>

    {error && <p role="alert" className="rounded-lg border border-rose-800 bg-rose-950/40 p-3 text-sm text-rose-200">{error}</p>}
    {data?.sample_limited && <p role="status" className="rounded-lg border border-amber-800 bg-amber-950/40 p-3 text-sm text-amber-200">This view uses only the latest {data.sample_limit.toLocaleString()} rows per source. Counts are incomplete for this period.</p>}
    {!data && loading && <p className="text-sm text-slate-400">Loading model records…</p>}

    {data && <>
      <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-4">
        {metrics.map(metric => <div key={metric.label} className="rounded-xl border border-slate-800 bg-slate-900/70 p-4">
          <p className="text-xs font-medium uppercase tracking-wide text-slate-400">{metric.label}</p>
          <p className="mt-2 text-2xl font-semibold text-white">{metric.value}</p>
          <p className="mt-1 text-xs text-slate-500">{metric.note}</p>
        </div>)}
      </div>

      <div className="grid gap-4 lg:grid-cols-2">
        <section className="rounded-xl border border-slate-800 bg-slate-900/60 p-5">
          <h2 className="flex items-center gap-2 font-semibold text-white"><ScanLine size={17} className="text-sky-400" /> OCR confidence distribution</h2>
          <p className="mt-1 text-xs text-slate-400">{recognition?.confidence.count ?? 0} scored candidates. Scores are grouped into fixed bands.</p>
          <div className="mt-5 space-y-4">
            {recognition?.confidence.bands.map(band => <div key={band.label} className="grid grid-cols-[5.5rem_1fr_2.5rem] items-center gap-3 text-xs">
              <span className="text-slate-300">{band.label}</span>
              <div className="h-3 overflow-hidden rounded-full bg-slate-800"><div className="h-full rounded-full bg-sky-500" style={{ width: `${(band.count / maxBand) * 100}%` }} /></div>
              <span className="text-right font-medium text-white">{band.count}</span>
            </div>)}
          </div>
          {!recognition?.count && <p className="mt-4 text-sm text-slate-500">No OCR candidates in this period.</p>}
        </section>

        <section className="rounded-xl border border-slate-800 bg-slate-900/60 p-5">
          <h2 className="font-semibold text-white">Review outcomes</h2>
          <p className="mt-1 text-xs text-slate-400">Current state of each stored plate candidate.</p>
          <dl className="mt-4 grid grid-cols-2 gap-3 text-sm">
            {(['ACCEPTED', 'REVIEW_REQUIRED', 'REJECTED'] as const).map(key => <div key={key} className="rounded-lg border border-slate-800 bg-slate-950/60 p-3">
              <dt className="text-xs text-slate-400">{key.replace('_', ' ')}</dt><dd className="mt-1 text-xl font-semibold text-white">{status[key] || 0}</dd>
            </div>)}
            <div className="rounded-lg border border-slate-800 bg-slate-950/60 p-3"><dt className="text-xs text-slate-400">Human reviewed</dt><dd className="mt-1 text-xl font-semibold text-white">{recognition?.human_reviewed || 0}</dd></div>
          </dl>
          <p className="mt-3 text-xs text-slate-400">{recognition?.human_corrected || 0} accepted human reviews changed the OCR text. This correction count is not an accuracy measurement.</p>
        </section>
      </div>

      <div className="grid gap-4 lg:grid-cols-2">
        <section className="rounded-xl border border-slate-800 bg-slate-900/60 p-5">
          <h2 className="font-semibold text-white">Model versions observed</h2>
          <div className="mt-4 space-y-4 text-sm">
            <div><h3 className="mb-2 text-xs font-medium uppercase tracking-wide text-slate-400">Vehicle detector · frames</h3>{data.detection.models.length ? data.detection.models.map(model => <p key={model.name} className="flex justify-between gap-3 border-t border-slate-800 py-2"><span className="break-all text-slate-300">{model.name}</span><strong className="text-white">{model.count}</strong></p>) : <p className="text-slate-500">No frames</p>}</div>
            <div><h3 className="mb-2 text-xs font-medium uppercase tracking-wide text-slate-400">OCR model · candidates</h3>{recognition?.ocr_models.length ? recognition.ocr_models.map(model => <p key={model.name} className="flex justify-between gap-3 border-t border-slate-800 py-2"><span className="break-all text-slate-300">{model.name}</span><strong className="text-white">{model.count}</strong></p>) : <p className="text-slate-500">No candidates</p>}</div>
          </div>
        </section>
        <section className="rounded-xl border border-slate-800 bg-slate-900/60 p-5">
          <h2 className="font-semibold text-white">Camera coverage</h2>
          <p className="mt-1 text-xs text-slate-400">Frame and recognition activity by camera in this period.</p>
          <div className="mt-4 overflow-x-auto"><table className="w-full text-left text-sm"><thead><tr className="text-xs text-slate-400"><th className="pb-2 pr-2 font-medium">Camera</th><th className="pb-2 px-2 text-right font-medium">Frames</th><th className="pb-2 px-2 text-right font-medium">Candidates</th><th className="pb-2 px-2 text-right font-medium">Needs review</th><th className="pb-2 pl-2 text-right font-medium">Mean score</th></tr></thead><tbody>{data.cameras.map(camera => <tr key={camera.camera_id} className="border-t border-slate-800 text-slate-200"><td className="py-2 pr-2">{camera.camera_id}</td><td className="px-2 py-2 text-right">{camera.frames}</td><td className="px-2 py-2 text-right">{camera.recognitions}</td><td className="px-2 py-2 text-right">{camera.review_required}</td><td className="py-2 pl-2 text-right">{percent(camera.mean_confidence)}</td></tr>)}</tbody></table>{!data.cameras.length && <p className="py-4 text-slate-500">No activity recorded.</p>}</div>
        </section>
      </div>

      <p className="rounded-xl border border-amber-900/60 bg-amber-950/25 p-4 text-sm text-amber-100"><strong>OCR accuracy: not measured.</strong> {data.accuracy.reason} A reviewed or accepted result is not independent ground truth. Use permissioned, separately labelled images before reporting an accuracy percentage or drift.</p>
    </>}
  </section>;
}
