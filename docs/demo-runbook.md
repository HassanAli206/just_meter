# Demo runbook

Run these commands from the repository root in PowerShell. Keep `.env`, database dumps and WhatsApp sessions out of Git.

## Start

1. Start Docker Desktop. On a fresh clone, run `Copy-Item .env.example .env`, then set a unique `AUTH_JWT_SECRET` (at least 32 bytes), a URL-safe `POSTGRES_PASSWORD`, and demo account passwords in `.env` before first startup. The current laptop's ignored `.env` uses `BACKEND_PORT=18000` and `FRONTEND_PORT=15173` because the default ports were unavailable.
2. Run `docker compose config --quiet`, then `docker compose up -d --build` and `docker compose ps`. Database and backend should say `healthy`; frontend, alert worker and WhatsApp bridge should say `Up`.
3. Open the frontend at `http://localhost:15173` on this laptop (default on a fresh machine: `http://localhost:5173`). Open API docs at `http://localhost:18000/docs` here (default: port 8000). Sign in with the password configured for `admin@justmeter.gov`.

## Check

```powershell
docker compose ps
docker compose exec -T backend python -m alembic current
docker compose logs --tail 50 backend
docker compose logs --tail 50 alert-worker
docker compose logs --tail 50 whatsapp-bridge
Invoke-WebRequest http://localhost:18000/health -UseBasicParsing
Invoke-WebRequest http://localhost:18000/ -UseBasicParsing
Invoke-WebRequest http://localhost:15173/ -UseBasicParsing
```

Replace 18000/15173 with your `.env` ports. The phone page, dashboard and health endpoint should return HTTP 200. `0013_review_incidents (head)` is the current migration. The WhatsApp bridge can show `SCAN_QR` until paired; that is not a startup failure. External supervisory email is disabled by default.

## Automated tests

```powershell
docker compose run --rm --no-deps backend python -m backend.test_runner --postgres
docker compose run --rm --no-deps frontend npm run build
docker compose run --rm --no-deps whatsapp-bridge node --check server.js
```

The backend runner uses a temporary PostgreSQL schema, not the demo records. The first run can take several minutes. A passing suite does not measure camera or OCR accuracy.

## Manual walkthrough

1. **Overview:** check fleet and sighting totals and the alert area. Use the date filter; old demo records may be outside the default 30-day window.
2. **Fleet and vehicle profiles:** search a plate, open its profile, and inspect VIMS/duty context, evidence, timeline and predictive misuse watch. `INSUFFICIENT HISTORY` is expected without recent confirmed incidents.
3. **Camera and evidence:** as administrator, register a camera under **Live camera → Camera registration** with its department, area and allowed account. Only then use the same camera ID/area for live capture or video upload. Inspect **ANPR**, **Sightings** and **Evidence** afterward. OCR candidates and recorded-video observations require review; a detection is not proof of misuse.
4. **Cases:** use **Cases → Incident review queue** to group suitable trusted observations and have the permitted reviewer confirm or dismiss. Check that a dismissal does not contribute to predictive watch. Review any draft challan and its evidence before approval; avoid dispatching a notice during a dry run.
5. **Mobile camera:** laptop scanning works on the backend localhost page. A phone requires an HTTPS URL even on the same Wi-Fi. Run `docker compose --profile mobile up -d mobile-tunnel`, inspect `docker compose logs --tail 30 mobile-tunnel`, copy its HTTPS URL into `MOBILE_SCANNER_URL` in `.env`, and run `docker compose up -d --force-recreate frontend`. First register the selected camera ID and area with a real department, location, coordinates, direction and your administrator email. Pairing now refuses an absent, inactive or mismatched registration. Refresh the dashboard, open **Live camera → Mobile camera**, scan the QR code, and allow camera access. The phone page receives the camera ID and area from the pairing link. The pairing token expires after 20 minutes. If the tunnel URL changes, update `.env` and recreate the frontend.
6. **WhatsApp:** open the WhatsApp settings button in the header. `SCAN_QR` means the bridge is running and waiting for account pairing. Pair only an account you control. Inspect status and QR without sending a message; an actual send is an external action and requires a valid recipient and explicit demo intent. The bridge host port is bound to `127.0.0.1`.

After code changes, `docker compose up -d --build` is required. `docker compose restart` alone keeps old images. `docker compose down` preserves named database and WhatsApp volumes; `down -v` deletes them.
