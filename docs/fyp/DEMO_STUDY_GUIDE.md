# GovTrack FYP demo and technical study guide

Reviewed against the current repository on 9 December 2026. This is a rehearsal guide for the **original 18-module scope**. It describes the academic prototype as implemented; it does not claim institutional deployment or measured AI accuracy.

## The one-minute explanation

GovTrack receives camera observations of road vehicles. YOLO11 detects vehicle classes, the ANPR pipeline reads candidate plates, and uncertain reads go to a person for review. Accepted plates can be matched to registered vehicles and assessed against configured area, time, route and duty information. Findings, risk, evidence, cases and reports are separate layers. A camera sighting is an observation, not proof that a person misused a vehicle. The UI is React/Vite, the API is FastAPI, records are in PostgreSQL, and Docker Compose runs the local services.

```mermaid
flowchart LR
    Camera[Registered camera or recorded upload] --> Event[Frame event and vehicle detection]
    Event --> OCR[Plate candidate and OCR confidence]
    OCR -->|uncertain| Review[Human ANPR review]
    OCR -->|accepted| Match[Registry and VIMS match]
    Review -->|accepted with trusted source| Match
    Match --> Rules[Compliance and duty checks]
    Rules --> Risk[Risk and review tasks]
    Rules --> Evidence[Selective evidence archive]
    Rules --> Sighting[Observation history]
    Sighting --> Incident[Human incident review]
    Incident --> Watch[Read-only misuse watch]
    Sighting --> Case[Prototype case eligibility]
    Evidence --> Case
    Case --> Decision[Independent approval and issued PDF]
    Event --> Dashboard[Dashboard and model monitoring]
```

**Important distinction:** Incident review and the current four-observation challan draft trigger are separate prototype paths. A confirmed incident contributes to the read-only misuse watch; it does not itself authorise a penalty. The four-observation threshold and fine formula are prototype assumptions awaiting policy validation.

## 1. Start and check the local system

From `D:\fyp\just_meter` in PowerShell, start Docker Desktop, then:

```powershell
docker compose config --quiet
docker compose up -d
docker compose ps
Invoke-WebRequest http://localhost:18000/health -UseBasicParsing
```

On this demo laptop, the dashboard is `http://localhost:15173`, API docs are `http://localhost:18000/docs`, and the backend health route is port `18000`. On a fresh machine, read `FRONTEND_PORT` and `BACKEND_PORT` in `.env`; defaults are `5173` and `8000`. Use `docker compose up -d --build` after source changes or on first setup. `db` and `backend` should be healthy. Sign in as the configured administrator account; the demo account identifier is `admin@justmeter.gov`, and its current password should be read from the local setup, not printed in the presentation.

If something fails, run `docker compose logs --tail 50 backend`, `docker compose logs --tail 50 frontend`, and `docker compose logs --tail 50 mobile-tunnel`. The WhatsApp bridge showing `SCAN_QR` means it is waiting for pairing. External email delivery is disabled by default. Do not use `docker compose down -v`: that removes named data volumes.

Automated check, when time permits:

```powershell
docker compose run --rm --no-deps backend python -m backend.test_runner --postgres
docker compose run --rm --no-deps frontend npm run build
```

The last recorded isolated PostgreSQL run passed 195/195 tests; the frontend build passed. These tests use synthetic or stubbed inputs and do not measure field-camera accuracy.

## 2. The main live observation workflow

1. **Overview:** show fleet and observation totals. Change the date range if old demo data is outside the default window. Explain the totals as database summaries, not unique vehicles unless a label explicitly says so.
2. **Fleet:** select a registered demo vehicle and note its exact plate, department, approved area and duty context. If there is no appropriate test vehicle, use an existing fictional record; do not import real personal data for the demo.
3. **Live camera → Camera registration:** as Administrator, register or check the camera ID, department, area and allowed account. Camera ID and area must match the capture form. This admission check prevents an unregistered camera from being treated as a trusted source.
4. **Capture:** choose Laptop Camera, Mobile Camera, or Analyze Recorded Video. Laptop browser camera needs localhost/HTTPS permission. For a phone, run `docker compose --profile mobile up -d mobile-tunnel`, generate a fresh QR under Live camera → Mobile camera, scan it, grant camera permission, and watch the desktop live preview. The phone token expires after 20 minutes; regenerate after tunnel restart.
5. **Observe:** the page shows frame/vehicle detections and plate candidates. Vehicle boxes come from YOLO11; OCR comes from FastALPR. Repeated frames may show the same physical vehicle. A successful phone preview proves transport works, not OCR accuracy.
6. **ANPR:** an uncertain or invalid-format read appears for human correction. The page preserves raw text, confidence, review reason and crop. An accepted read should only be linked to a vehicle after identity review. Recorded uploads with unverified capture time remain review-only and cannot create enforcement history simply because their plate was accepted.
7. **Sightings / Vehicle profiles:** an accepted matched plate can create a registered-vehicle sighting. Open its profile to see registry, duties, movement, risk and related events. An unknown accepted plate may remain in generic detection history without a government-vehicle match.
8. **Violations / Evidence:** a configured rule can return LAWFUL, VIOLATION or REVIEW_REQUIRED. New routine lawful reads and no-plate frames keep metadata without new images. Review-required reads and saved registered-vehicle violation or unresolved-compliance findings retain evidence images. Older routine evidence may still be visible from the previous policy.
9. **Cases → Incident review queue:** use an eligible trusted violation sighting to create a review incident. A supervisor/admin can confirm or dismiss with a reason. The misuse watch only counts human-confirmed incidents; pending/dismissed incidents do not contribute.
10. **Cases → Challan:** show an existing test case if available. The prototype draft trigger needs four eligible dated violation observations; one new sighting will not necessarily create a draft. Separate preparer and approver accounts are required. Approval checks evidence and case inputs; issuance stores a fixed PDF. Avoid real notification sending in a rehearsal.
11. **Reports / Audit / Model quality:** show report export, action history and confidence distributions. State that model accuracy says `NOT_MEASURED` because no independent labelled evaluation set is connected.

### What to do when a demo step has no data

| Screen | Why it may be empty | Accurate explanation |
|---|---|---|
| ANPR review | No low-confidence/invalid candidate yet | The queue only shows reads needing review; do not force a wrong plate to make a case. |
| Evidence | Recent reads were routine | New routine images are intentionally not archived; old archive rows remain. |
| Violations | No configured rule was breached or source context is uncertain | The decision engine can return lawful or review required. |
| Misuse watch | Fewer than two recent confirmed incidents | `INSUFFICIENT_HISTORY` is a deliberate abstention, not a forecast of no risk. |
| Challans | Four eligible observations and required evidence are absent | Draft eligibility is conditional; no case is automatically issued. |
| Model quality accuracy | No independent labelled ground truth | Confidence distribution is available; precision/recall and OCR accuracy are not measured. |

## 3. Module map: what it does, where to show it, where it lives

| Module | Explain in one sentence | UI / manual view | Main implementation |
|---|---|---|---|
| 9.1 Vehicle detection | YOLO11 finds road-vehicle boxes in frames. | Live camera, frame events | `backend/detectors.py`, `backend/main.py`, `frontend/src/pages/LiveCameraPage.tsx` |
| 9.2 Tracking | Per-camera IDs link nearby observations and count configured crossings. | Live camera tracking panel, profile trail | `backend/tracking.py`, `backend/tracking_store.py` |
| 9.3 ANPR | Detects and reads plates, then defers uncertain identity to a human. | ANPR review | `backend/detectors.py`, `backend/anpr.py`, `frontend/src/pages/ANPRReviewPage.tsx` |
| 9.4 Verification | Compares limited observed attributes to registry data and asks for review on mismatch. | Vehicle profile verification panel | `backend/vehicle_verification.py`, `backend/verification_api.py` |
| 9.5 VIMS | Previews and imports a versioned offline registry exchange. | VIMS → sample, preview, history | `backend/vims_schema.py`, `backend/vims_store.py`, `backend/vims_api.py` |
| 9.6 Digital twin | Joins one vehicle's registry and observation history by stable ID. | Vehicle profiles | `backend/digital_twin.py`, `backend/digital_twin_api.py` |
| 9.7 Compliance | Explains rule outcomes from approved time, area, route and duty context. | Sightings, Violations, profile | `backend/compliance_engine.py`, `backend/main.py` |
| 9.8 Geofencing | Checks configured authorized and restricted polygons. | Zones, Violations | `backend/geofencing.py`, `backend/route_store.py` |
| 9.9 Duty | Checks imported assignment/duty records at capture time and supports officer review. | VIMS → Duty verification, profile | `backend/duty_verification.py`, `backend/duty_store.py` |
| 9.10 Risk | Scores a finding for review priority and queues high-risk alerts. | Violations, Overview alerts | `backend/risk_engine.py`, `backend/risk_store.py`, `backend/alert_worker.py` |
| 9.11 Movement | Shows linked checkpoint sequence and reviewable route findings. | Vehicle profile movement panel | `backend/movement.py`, `backend/movement_api.py` |
| 9.12 Predictive misuse | Rule-based early warning from recent confirmed incidents. | Vehicle profile misuse watch | `backend/predictive.py`, `backend/digital_twin.py`, `backend/digital_twin_api.py` |
| 9.13 Dashboard | Aggregates fleet, activity, compliance and alert counts. | Overview | `backend/dashboard.py`, `frontend/src/pages/ExecutiveDashboardPage.tsx` |
| 9.14 Evidence | Selectively archives review/case images with integrity hashes. | Evidence | `backend/storage.py`, `frontend/src/pages/EvidencePage.tsx` |
| 9.15 Challans | Stores a reviewed case lifecycle and fixed issued PDF. | Cases | `backend/challan_store.py`, `backend/challan_api.py`, `backend/challan_pdf.py` |
| 9.16 Reporting/audit | Exports summaries and preserves action history. | Reports, Audit | `backend/governance_api.py`, `backend/audit.py` |
| 9.17 RBAC | Restricts records and actions by role and department. | Sign-in, Users; compare roles | `backend/auth.py`, `backend/access.py`, `frontend/src/context/permissions.ts` |
| 9.18 Model monitoring | Shows confidence/review patterns and model versions, not accuracy. | Model quality (Admin/Auditor) | `backend/model_monitoring.py`, `frontend/src/pages/ModelMonitoringPage.tsx` |

The watch endpoint is `GET /api/vehicles/{vehicle_id}/misuse-watch`; it reads confirmed review incidents and does not create enforcement records.

## 4. Administration and secondary workflows

### VIMS and registry

VIMS is an **offline JSON exchange**, not a live institutional connection. In VIMS, download the fictional example, select it, and choose **Validate and preview**. Preview does not write records. **Apply reviewed import** does write and may conflict with existing demo data, so use a prepared test batch only if its effects are understood. The backend validates foreign links, timestamps, duplicate IDs and overlapping assignments in one transaction. Source revisions and run history are visible. Fleet is the locally searchable registry; imported source-owned fields must be changed through the source exchange.

### Roles

Administrator manages cameras, registry, zones, VIMS and users. Transport Officer sees assigned-department operations and can prepare cases. Supervisory Officer can independently review/approve within their department. Auditor reads reports, audit and model quality but has no operational camera view. Accounts without a department assignment should not see department records. A case preparer cannot approve their own case; an appeal decision needs an uninvolved reviewer.

### Evidence and database

PostgreSQL stores registry, observations, cases, source history and evidence metadata; image files live under mounted `data/snapshots/`. Alembic applies schema migrations on startup. An evidence row records file paths and SHA-256 hashes; Verify recomputes hashes to detect modification. A database backup alone cannot restore evidence images. The last test run used an isolated schema, not the live demo database.

### Alerts and WhatsApp

High/Critical supervisory alerts are review notifications, not issued penalties. The alert worker has a durable queue and external email delivery is disabled by default. The WhatsApp bridge can show `SCAN_QR` until paired; pairing and sending are separate from the core camera/ANPR pipeline. A generated WhatsApp URL or provider acceptance is not proof of recipient acknowledgment.

## 5. Questions to rehearse aloud

1. **Why YOLO11 and FastALPR?** They provide a working detector/OCR baseline integrated with Python/OpenCV. No local fine-tuning or measured local-plate accuracy is claimed; the next research contribution requires permissioned labels and evaluation.
2. **Why React, FastAPI and PostgreSQL?** React handles the interactive camera/review UI, FastAPI exposes typed Python inference and workflow APIs, and PostgreSQL provides relational transactions, constraints and migrations for linked records. Docker Compose makes the multi-service demo reproducible.
3. **Is the predictive module AI?** The present watch is an explainable rule-based baseline. It is not a trained predictor or calibrated probability. A labelled target, training/evaluation split and comparison are still pending.
4. **How do you avoid false accusations?** OCR uncertainty and unverified video time go to review; compliance decisions include reasons; cases require evidence and independent human approval. These are safeguards, not proof that every model error is eliminated.
5. **Why do some modules overlap?** Detection finds objects, tracking links observations, ANPR reads identity candidates, compliance checks rules, risk prioritizes review, evidence preserves qualifying files, and cases record human decisions. The boundaries share the same observation but have different outputs. Incident aggregation still needs improvement.
6. **What proves production readiness?** The current suite proves specified software behavior on isolated data. Field accuracy, labelled datasets, approved policy, recovery, security hardening and institutional acceptance are still open. Present the system as a tested academic prototype.
7. **Why does Evidence not contain every image?** Routine accepted reads and no-plate frames now keep metadata without new image files. Uncertain identities and actionable registered-vehicle findings retain images and hashes. Historical routine files remain until a separate retention policy is approved.

## 6. Three-pass rehearsal

1. **Pass one, no edits:** start services, sign in, walk Overview → Fleet → Profile → Live camera → ANPR → Sightings → Violations → Evidence → Cases → Reports/Audit → Model quality. Note which views have usable existing demo records.
2. **Pass two, one controlled capture:** register/check a test camera, capture one vehicle/plate, narrate every resulting record and explain if it is lawful, review required or a violation. Confirm phone pairing and desktop preview before the panel arrives.
3. **Pass three, role handoff and failures:** use separate demo roles for case preparation/review, show denied access where appropriate, demonstrate a missing-history predictive watch, and practise explaining an OCR miss without promising unsupported accuracy.

Keep a printed note of camera ID, area, test plate, known case ID, role accounts and local ports. Use fictional/authorised demo data. Rehearse the exact sequence on the same machine and database snapshot that will be used for the panel.

## Source documents

- [Demo runbook](../demo-runbook.md)
- [Implementation status and 18-module scorecard](../modules/implementation-status.md)
- [Module guides](../modules/)
- [Developer setup](../../DEVELOPER_SETUP.md)
