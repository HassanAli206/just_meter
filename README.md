# GovTrack AJK / Just Meter

GovTrack is an academic prototype for **Government Vehicle Monitoring and Compliance**. It combines vehicle detection, tracking, ANPR, registry verification, compliance/risk review, movement intelligence, evidence management, digital challans, reporting and role-based access. Camera observations support human review; a sighting alone does not establish a person's liability. The application uses React/Vite, FastAPI, PostgreSQL, and Docker Compose.

> **Current scope:** Work is focused on the original 18-module scope document (the PDF itself remains outside this repository; see the [implementation status and scorecard](docs/modules/implementation-status.md)). Scope v2 is a proposal parked for supervisor and FYP committee review; it is not the active implementation target. No S&GAD partnership or deployment is claimed.

## Start locally

Install Docker Desktop with Docker Compose. From the repository root:

```powershell
Copy-Item .env.example .env
# Edit .env and set a unique AUTH_JWT_SECRET and POSTGRES_PASSWORD.
docker compose up -d --build
docker compose ps
```

Open the dashboard at <http://localhost:5173> and the API documentation at <http://localhost:8000/docs>. The demo administrator is `admin@justmeter.gov` with password `admin123` unless changed in `.env` before first startup. Change demo passwords for any shared deployment.

For required files, environment variables, alternate ports, mobile scanning, tests, and troubleshooting, follow [Developer setup](DEVELOPER_SETUP.md).

## Scope and documentation

- [Original-scope implementation status and 18-module scorecard](docs/modules/implementation-status.md)
- [Scope v2 proposal pending review](docs/GovTrack_SGAD_Revised_Scope_v2.md)
- [Module implementation notes](docs/modules/)
- [API catalogue](docs/fyp-api-catalogue.md)
- [Database and risk architecture](docs/database-and-risk.md)
- [Automated supervisory alerts](docs/modules/automated-supervisory-alerts.md)
- [Detailed Docker commands](docs/setup-and-commands.md)
- [Demo runbook and manual test checklist](docs/demo-runbook.md)

The **66/90 (73.3%)** estimate is the current original-scope functional-coverage estimate, not an AI accuracy result or production-readiness measure. Scope v2 remains a pending proposal and does not replace the current 18-module evaluation.

## Repository handoff

Commit `docker-compose.yml`, all three Dockerfiles, `.dockerignore` files, `alembic.ini`, migrations, lockfiles, `.env.example`, and the source code. Keep `.env`, snapshots, local exports, WhatsApp sessions, dependency folders, and Docker volumes private. The tracked legacy registry CSV contains vehicle records and a small number of contact fields; review it before publishing the repository publicly.
