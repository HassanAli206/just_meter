# Compliance Decisions and Violation Risk

> **Original scope targets: 9.7 Compliance Monitoring and 9.10 Risk Assessment.** Scope v2 remains a proposal pending supervisor and FYP committee review. Configured checks and risk outputs are prototype results; validate policy rules and their limits before treating them as official determinations.

Updated 11 October 2026.

## Status

The 9.7 **70%** figure is a historical estimate under the original scope. Area, duty-hours, polygon, route-date and capture-time assignment/duty checks are generic prototype rules; validate applicable policy and exceptions before operational use.

The 9.10 **90%** figure is a historical estimate under the original scope. Existing versioned risk policies and recurrence factors are internal review-priority foundations only; sighting recurrence alone should not be treated as proof or penalty authority.

See [Database and risk assessment](../database-and-risk.md) for policy fields, scoring, review tasks, container commands and limitations.

## Decisions

| Outcome | Meaning |
|---|---|
| `LAWFUL` | Configured checks passed |
| `VIOLATION` | Configured checks failed |
| `REVIEW_REQUIRED` | OCR or required policy information needs review |
| `UNREGISTERED` | No government registry match |

Rules retain identifiers, outcomes, reasons and criteria. PostgreSQL stores the original decision snapshot. Accepted manual ANPR review uses the archived capture time; risk history is bounded relative to that time.

## Risk persistence and interface

- `backend/risk_engine.py`: pure scoring and configuration validation.
- `backend/risk_store.py`: policy versions, historical context, assessment persistence and task routing.
- `backend/storage.py`: atomic detection/sighting/risk/task writes and persistent duplicate suppression.
- `frontend/src/components/RiskAssessmentPanel.tsx`: explanation, officer queue, acknowledgment and administrator policy editing.
- Authorized Vehicles provides the assignment risk context field.

A task acknowledgment records receipt, not challan approval. The separate digital challan module handles draft review, approval, issuance and officer-recorded appeals. Movement findings remain human-review items and do not automatically create challans.

## Validation

Run the full suite against a disposable PostgreSQL schema:

```powershell
docker compose run --rm --no-deps backend python -m backend.test_runner --postgres
```

The suite covers scoring, policy versions, permissions, transactional rollback, historical windows, import repeatability, retained relationships and restart-safe duplicate suppression. Model inference accuracy is outside these tests.
