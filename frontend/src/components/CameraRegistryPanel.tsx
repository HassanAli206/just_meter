import { useEffect, useState } from 'react';
import { governanceRequest } from '../api/client';
import { useAuth } from '../context/AuthContext';

type Camera = { camera_id: string; revision: number; department_id: number; camera_area: string;
  location: string; latitude: number; longitude: number; direction: string; permitted_users: string[]; active: boolean };

export function CameraRegistryPanel({ cameraId, cameraArea }: { cameraId: string; cameraArea: string }) {
  const { user } = useAuth();
  const [departments, setDepartments] = useState<{ id: number; name: string }[]>([]);
  const [form, setForm] = useState({ department_id: '', location: '', latitude: '', longitude: '', direction: '', users: user?.email || '', active: true });
  const [revision, setRevision] = useState(0);
  const [message, setMessage] = useState('');
  const [busy, setBusy] = useState(false);
  useEffect(() => {
    let cancelled = false;
    setMessage('Loading registration...');
    Promise.all([governanceRequest<Camera[]>('camera-registry'), governanceRequest<{ id: number; name: string }[]>('departments')])
      .then(([cameras, deps]) => {
        if (cancelled) return;
        setDepartments(deps);
        const camera = cameras.find(c => c.camera_id === cameraId.trim());
        setRevision(camera?.revision || 0);
        setForm(camera ? { department_id: String(camera.department_id), location: camera.location,
          latitude: String(camera.latitude), longitude: String(camera.longitude), direction: camera.direction,
          users: camera.permitted_users.join(', '), active: camera.active } :
          { department_id: '', location: '', latitude: '', longitude: '', direction: '', users: user?.email || '', active: true });
        setMessage(camera ? `Registered area: ${camera.camera_area}. Revision ${camera.revision}.` : 'Register this camera before capturing or uploading.');
      }).catch(e => { if (!cancelled) setMessage(e.message); });
    return () => { cancelled = true; };
  }, [cameraId, user?.email]);
  const save = async () => {
    if (!form.latitude.trim() || !form.longitude.trim()) { setMessage('Enter camera coordinates.'); return; }
    setBusy(true);
    try {
      const camera = await governanceRequest<Camera>(`camera-registry/${encodeURIComponent(cameraId.trim())}`, 'PUT', {
        department_id: Number(form.department_id), camera_area: cameraArea, location: form.location,
        latitude: Number(form.latitude), longitude: Number(form.longitude), direction: form.direction,
        permitted_users: form.users.split(',').map(s => s.trim()).filter(Boolean), active: form.active, expected_revision: revision,
      });
      setRevision(camera.revision); setMessage(`Camera saved for ${cameraArea}. Revision ${camera.revision}.`);
    } catch (e) { setMessage(e instanceof Error ? e.message : 'Camera could not be saved'); }
    finally { setBusy(false); }
  };
  return <details className="border border-slate-700 rounded p-3 text-xs space-y-2">
    <summary className="cursor-pointer font-semibold">Camera registration</summary>
    <p>Configure the selected camera ID and area. Camera registration does not verify its clock or the origin of uploaded files.</p>
    <label className="block">Department<select className="w-full bg-slate-900 p-2" value={form.department_id} onChange={e => setForm({ ...form, department_id: e.target.value })}>
      <option value="">Select department</option>{departments.map(d => <option key={d.id} value={d.id}>{d.name}</option>)}
    </select></label>
    {(['location', 'latitude', 'longitude', 'direction', 'users'] as const).map(key => <label className="block" key={key}>
      {key === 'users' ? 'Permitted administrator emails (comma separated)' : key}
      <input className="w-full bg-slate-900 p-2 rounded" value={form[key]} onChange={e => setForm({ ...form, [key]: e.target.value })} />
    </label>)}
    <label className="block"><input type="checkbox" checked={form.active} onChange={e => setForm({ ...form, active: e.target.checked })} /> Active</label>
    <button disabled={busy || !cameraId.trim()} onClick={save} className="p-2 bg-cyan-800 rounded">{busy ? 'Saving...' : 'Save registration'}</button>
    <p role="status">{message}</p>
  </details>;
}
