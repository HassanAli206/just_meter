# Predictive misuse watch: initial implementation

The vehicle profile displays a read-only 30-day early warning from the past 60 days of **human-confirmed review incidents** linked to the vehicle. The API is `GET /api/vehicles/{vehicle_id}/misuse-watch` and uses the digital twin's role and department restrictions. Pending and dismissed incidents do not contribute.

The method counts **distinct calendar days**, rather than raw observations, in the most recent and preceding 30-day windows. It produces three inspectable signals: repeated confirmed-incident days, a rise across the two windows, and a criterion repeated across at least two recent confirmed incidents. One signal produces `REVIEW`; two or more produce `WATCH`. With fewer than two recent incidents and no signal it reports `INSUFFICIENT_HISTORY`. The response includes counts, signals, and supporting incident IDs. It never changes risk scores, cases, notifications, or challan eligibility.

This is an explainable rule-based signal, not a trained forecast or a probability of future misuse. It abstains when no incidents have been confirmed. Observation coverage may differ by camera or period, and one incident can span multiple days. Policy approval, representative historical evaluation, and false-alert measurement are required before operational use. The feature remains a partial implementation of the original predictive analytics module.

## Manual check

1. Open the frontend URL printed by `docker compose ps` (port 15173 in the current local environment), sign in, and open **Vehicle Digital Twin**.
2. Choose a registry vehicle. The **Predictive misuse watch** card shows the recent and prior 30-day incident-day counts, status, reasons and supporting incident IDs. A vehicle without two recent confirmed incidents should show `INSUFFICIENT HISTORY`; this is expected, not a broken calculation.
3. Open **Challans → Incident review queue** to inspect confirmed incidents. Only `CONFIRMED` incidents with linked observations inside the past 60 days contribute. Dismissed and pending incidents must have no effect. Confirming incidents requires eligible trusted observations and the appropriate reviewer role; use authorized test data only.
4. For a positive scenario, use three separately confirmed incidents observed on three different days in the recent 30-day window. This produces a repeated-days signal; if the preceding 30-day window has fewer incident days, it also produces a rising-trend signal and `WATCH`. If two recent incidents share a violation criterion, the card adds a recurring-criterion signal. Refresh the vehicle profile after decisions.
5. Inspect `GET /api/vehicles/{vehicle_id}/misuse-watch` in API docs at the backend URL printed by `docker compose ps` (port 18000 locally). It must require login; an unknown ID returns 404. The response includes `method`, `signals`, and incident IDs. The endpoint does not create cases or send notifications.
