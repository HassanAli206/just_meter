# 9.15 Digital Challan

> **Original scope target: 9.15 Digital Challan.** Scope v2 remains a proposal pending supervisor and FYP committee review. The original scope calls for draft generation linked to confirmed violation events, officer review/approval, issuance, appeal/resolution, status tracking and archiving. It does not specify the current prototype's fourth-observation threshold or fine formula.

The case register preserves records and provides a persisted review workflow. The prototype opens a draft for the fourth and later dated confirmed violation observations, using its configured formula. This is an implementation assumption, not a requirement stated by the original scope or an approved S&GAD rule. Cases use stable `vehicles.id`, and a unique triggering `sighting_id` prevents duplicate cases for the same observation.

## Workflow and roles

```mermaid
stateDiagram-v2
    [*] --> DRAFT: Eligible observation / historical draft request
    DRAFT --> APPROVED: Independent supervisor or admin approval
    DRAFT --> REJECTED: Reviewer rejects
    APPROVED --> REJECTED: Reviewer rejects
    APPROVED --> DRAFT: Reopen for correction
    REJECTED --> DRAFT: Reopen for correction
    APPROVED --> ISSUED: Officer issues
    ISSUED --> APPEALED: Officer records appeal
    APPEALED --> UPHELD: Uninvolved reviewer dismisses appeal
    APPEALED --> CANCELLED: Uninvolved reviewer allows appeal
    ISSUED --> CANCELLED: Supervisor / admin cancellation
    UPHELD --> CANCELLED: Supervisor / admin cancellation
```

- Existing role checks permit authorized staff to request a draft when the prototype threshold is met. Auditor has read-only access, including archived PDFs.
- Administrator or Supervisory Officer approves/rejects/reopens. The officer who prepared or amended a case cannot approve that case.
- Administrator or Transport Officer can amend the draft fine with a reason. Approval freezes the case snapshot.
- An officer records an appeal and its grounds/appellant details in notes. An uninvolved Administrator or Supervisory Officer resolves it; the approver, issuer and appeal-recording officer cannot decide that appeal.
- Issued or upheld cases may be sent through the existing notification integration. Pending appeals and cancellations block sending.
- Rejection, cancellation and appeal decisions preserve prior actions and the original issued document. There is no delete-case route.

The prototype currently uses a three-warning/fourth-sighting trigger and a formula-based amount. The original scope describes confirmed violation events but does not prescribe that threshold or amount. Treat them as configurable prototype behavior pending supervisor/committee scope review and validation of the actual departmental procedure. A sighting count alone does not establish liability; officer review and approval remain necessary.

Administrators, Transport Officers and Supervisory Officers can create incident review records from linked sightings. A supervisor or administrator can confirm or dismiss an incident with a versioned reason. Unknown/declared-time and recorded-video observations cannot be confirmed. This incident-review queue is additive to the original draft lifecycle; it does not itself establish authorization to issue a penalty.

## Review, evidence and immutable documents

The review screen shows current case inputs. Approval sends both `expected_version` and `review_fingerprint`. If registry details, supporting compliance or evidence metadata changed since the screen loaded, approval returns 409 and requires a new review.

Historical cases retain their original basis and document. For any formal draft, verified evidence for the charged observation and matching SHA-256 hashes for included archive files are checked at approval and issuance. An approved case whose inputs change must be reviewed again. Evidence must be reviewed through the existing Evidence screen.

Issuance sets fixed issuer/issue/due dates, renders the PDF once with supporting history, evidence hashes and an archived evidence image, stores its bytes and SHA-256 digest in PostgreSQL, and attaches evidence references. Subsequent downloads return those exact bytes, including after a plate correction or cancellation. The case register shows the current status; the archived document explicitly advises checking that status.

There are no fabricated bank accounts or banking PSIDs in the issued document or generated challan notices. Payment collection and bank settlement are not integrated. Old singular plate PDF/detail routes now require a persisted issued/upheld case and do not mutate evidence on GET.

## Persistence and code locations

Migrations: `migrations/versions/0004_challans.py` and additive incident migration `0013_review_incidents`.

| Component | Location / purpose |
|---|---|
| `Challan`, `ChallanEvent` | `backend/db_models.py`: stable reference, vehicle/trigger FKs, status/version, fine, actors/dates, approval snapshot/fingerprint, original PDF/hash; append-only application action records |
| `_ensure_challan_draft` | `backend/challan_store.py`: eligibility, unique trigger and automatic draft creation |
| `_challan_history`, `_challan_snapshot` | Stable-ID chronological violation context and relational evidence aggregation |
| `_check_challan_evidence` | Verified charged-observation evidence, archive path containment and file integrity |
| `challan_action` | Role/actor checks, optimistic version checks, transitions, approval freeze, issuance and audited reasons |
| `create_incident`, `decide_incident` | Stable sighting grouping, department scoping, time-trust gate, versioned supervisor decision and append-only history |
| `_challan_log` | Case history plus shared `AuditEvent` records in the same transaction |
| `challan_document`, `issued_challan_data` | Archived bytes and authorized issued-case lookup, including corrected plates |
| `backend/challan_pdf.py` | Issued PDF renderer |
| `backend/challan_api.py` | Validated authenticated case APIs |
| `backend/storage.py`, `backend/duty_store.py` | Draft-creation hooks; stable-ID summaries distinguish eligibility from issuance |
| `backend/main.py` | Legacy-route compatibility and issued-case-only notification dispatch |
| `backend/digital_twin.py` | Challan action timeline stream and case references |
| `frontend/src/pages/ChallansPage.tsx` | Case directory, filters, evidence review, transitions, archived PDF, delivery and action history |
| `frontend/src/api/client.ts` | `ChallanCase`, `challanRequest` and authenticated requests |
| `tests/test_challan_workflow.py` | Lifecycle, integrity, identity, stale input, rollback, archive, authorization and mocked delivery tests |

## APIs

| Method and path | Behavior |
|---|---|
| `GET /api/challans?status=&vehicle_id=&limit=30&offset=0` | Paginated register, including rejected/cancelled archive; limit 1–100 |
| `POST /api/challans` | `{vehicle_id}` creates/opens a draft when the prototype's fourth confirmed, dated observation threshold is met; otherwise returns 400 |
| `GET /api/challans/incidents?status=&limit=50&offset=0` | Department-scoped incident review queue |
| `POST /api/challans/incidents` | `{sighting_ids:[...]}` creates an incident from unique, linked violation sightings for one vehicle/department |
| `POST /api/challans/incidents/{id}/decision` | `{decision:"CONFIRMED"|"DISMISSED", expected_version, reason}`; administrator/supervisor only |
| `GET /api/challans/{id}` | Snapshot, current review inputs/fingerprint, status/version, actors/dates, PDF hash and action history |
| `POST /api/challans/{id}/actions` | `action`, `expected_version`, `notes` (10–2000 characters); approval additionally uses `review_fingerprint`; amendment uses `fine_amount` (integer PKR 0–1,000,000) |
| `GET /api/challans/{id}/pdf` | Original archived issued PDF, including cancelled/appealed cases; returns 409 before issuance |
| `GET /api/challan/{plate}` | Compatibility lookup for latest issued/upheld case |
| `GET /api/challan/pdf/{plate}` | Compatibility read of the same archived document |
| `POST /api/send-notification` | For challans, requires `message_type=challan`, explicit `challan_id` reference and plate; amount/count/PDF come from the saved case, not client-supplied overrides |

Actions: `amend`, `approve`, `reject`, `reopen`, `issue`, `appeal`, `uphold`, `cancel`. Invalid transitions/stale versions return 409; role/self-approval violations return 403. All API routes require authentication.

Delivery events record `SENT`, `LINK_CREATED`, or `FAILED_OR_BLOCKED`. A generated WhatsApp URL is not marked sent. Pilot dispatch uses the transaction lock to serialize against appeals/cancellations. Provider acceptance is not recipient acknowledgment; network success followed by a database/process failure can still leave an uncertain delivery result. Manual challan delivery still has no durable outbox, automatic retry, or exactly-once external delivery. The separate [supervisory review alert outbox](automated-supervisory-alerts.md) does not issue or send challans.

## Docker and demonstration

```powershell
docker compose build backend frontend
docker compose run --rm --no-deps backend python -m backend.test_runner --postgres
docker compose run --rm --no-deps frontend npm run build
docker compose up -d db backend frontend
docker compose exec -T backend python -m alembic current
```

Startup applies the additive migration. The PostgreSQL named volume is retained. Tests use a disposable schema and temporary images; notification providers are mocked.

Open **Challans** to review the incident queue. From Violations, open a vehicle's history and create an incident review for a specific observation. A supervisor records a reasoned confirm/dismiss decision. This does not activate formal penalties. Existing cases and archived documents remain reviewable; any existing appeal/issuance workflow remains subject to its case permissions and evidence checks.

For the existing demo accounts, a practical separation is: Transport prepares, Admin approves/issues, Transport records an appeal, Supervisor decides it. Do not send notifications to real recipients during a demonstration unless intended.

On this computer, the app opens at `http://localhost:15173` (`FRONTEND_PORT`) and host PostgreSQL uses `127.0.0.1:15432` (`POSTGRES_PORT`) through ignored local `.env` overrides, because Windows reserved ports 5173 and 5433. Project defaults remain 5173 and 5433; container connections remain frontend port 5173 and `db:5432`.

The 118-test/production-build result below is historical validation of the earlier challan workflow, not validation of incident review. Incident UI and API changes need fresh frontend/backend verification before deployment. No browser-driven interaction test or real external send is claimed here.

## Remaining limits

Institutional approval of eligibility and penalties, direct appellant submission, payment integration, delivery acknowledgment and resilient external dispatch remain outstanding. No new case is automatically issued.
