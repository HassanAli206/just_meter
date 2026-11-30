# Automated supervisory review alerts

> **Original-scope supporting feature:** This page documents automated supervisory alerts. Scope v2 is a proposal pending supervisor and FYP committee review; its expanded notice workflow is not the active target.

## Scope and behavior

This sprint addresses section 7.1's automatic supervisory notification and acknowledgment gap. A new High or Critical risk task for a confirmed government vehicle violation creates one `supervisory_alerts` outbox row in the same PostgreSQL transaction. The unique `task_id` prevents duplicate alert rows. A duty review can create the alert when it confirms a previously unresolved violation, or supersede an unsent alert if a finding is reversed.

The worker requires a currently valid violation, a High/Critical assessment, an accepted ANPR recognition, a linked archived frame with matching SHA-256, and an active Supervisory Officer in the capture-time department. Appealed, cancelled or rejected linked challans block a pending send. Missing evidence, recipients or SMTP credentials stay visible in the queue. The message asks the supervisor to review evidence; it is **not** an issued penalty or a notice to the vehicle custodian.

Only internal supervisory review email is automated in this increment. Warning and issued-challan delivery through the existing email/WhatsApp endpoint remains a separate workflow. No real external send is required for the automated tests.

## Docker setup

Migration `0010_supervisory_alerts` is applied by backend startup. Docker Compose runs a separate `alert-worker` container using the backend image and the same PostgreSQL and snapshot volume. It polls every five seconds. The worker is present but **external sending is disabled by default** with `ALERT_DELIVERY_ENABLED=false` in `.env.example`.

Before enabling delivery, assign a real Supervisory Officer to each target department, configure SMTP in the ignored `.env`, and check the queued recipient and evidence. The worker reads its environment when the container starts; SMTP edits made in the backend UI do not update the worker container. Set `ALERT_DELIVERY_ENABLED=true` in `.env`, then recreate the worker:

```powershell
docker compose up -d --build backend alert-worker frontend
docker compose logs --tail 50 alert-worker
```

If a recipient or SMTP configuration is missing, the alert becomes `BLOCKED`. Administrators can fix the configuration and requeue it from the dashboard with a reason. `RETRY` is used for connection failures with bounded backoff. A worker stop during `SENDING`, or an ambiguous provider error, becomes `UNCERTAIN` and is not resent automatically. Check the provider's logs before any manual action. SMTP acceptance is recorded as `SENT`; it is not proof that a person read the email. The supervisor's dashboard acknowledgment is stored separately.

## API, UI and access

| Endpoint | Access | Purpose |
|---|---|---|
| `GET /api/alerts?status=ALL&limit=100&offset=0` | Administrator or Supervisory Officer | Department-scoped delivery history |
| `PATCH /api/alerts/{id}/acknowledge` | Administrator or same-department Supervisory Officer | Record human acknowledgment; suppress an unsent alert |
| `POST /api/alerts/{id}/retry` | Administrator | Requeue a current `BLOCKED` or `RETRY` alert with a reason |

The **Executive dashboard → Supervisory delivery and acknowledgment** panel shows queue state, recipient, attempts, provider acceptance and human acknowledgment. The current PostgreSQL department filter hides other departments' rows from Supervisory Officers. Audit events record queue creation, send outcomes, retries, acknowledgment and supersession.

Code: `backend/alert_store.py`, `backend/alert_worker.py`, `backend/alert_api.py`, `backend/db_models.py`, migration `0010_supervisory_alerts`, `frontend/src/components/SupervisoryAlertsPanel.tsx`, and `tests/test_supervisory_alerts.py`.

## Limits

The worker picks the first active supervisor assigned to the department; there is no supervisor-preference setting or recipient acknowledgment link. SMTP has no end-to-end exactly-once guarantee. Ambiguous outcomes need operator reconciliation. Historical risk tasks are not backfilled into outbound messages. Worker delivery is opt-in and requires configured credentials. Formal warnings to responsible parties, WhatsApp automation, SLA monitoring and external delivery receipts remain future work.
