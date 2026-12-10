# GovTrack implementation status — Original 18-module scope

**Reviewed: 9 December 2026 (Asia/Karachi).** The active target is the original 18-module scope in `GovTrack_ScopeDocument.pdf`. Scope v2 is parked pending review by the supervisor and FYP committee and is not an approved replacement. The original-scope scorecard below remains the current tracking basis.

**Current coverage estimate: 66.5/90 (73.9%) under the original-scope rubric.** The previous 64/90, 66/90 and 67/90 baselines remain in dated milestone notes. This is a functional-coverage estimate only; it is not an AI accuracy result, production-readiness measure, or institutional acceptance.

**Current implementation state:** The application continues to target vehicle detection/tracking, ANPR, verification, VIMS, compliance/risk, movement intelligence, dashboard, evidence, digital challans, reporting/audit, RBAC and model monitoring as defined by the original scope. Recent source-review, camera-registration, alert, incident-review, and predictive-watch work remains additive support. Current code/runtime validation is recorded below.

**Validation note:** The 9 December rebuilt-image regression passed 193 backend tests against an isolated PostgreSQL schema; the frontend TypeScript/Vite production build passed. Running backend/database are healthy, and the monitoring HTTP route returned 200 for an administrator and auditor and 403 for a transport officer. The live 30-day response contained 300 frames and 82 plate candidates, with OCR accuracy explicitly `NOT_MEASURED`. The mobile camera path passed a separate manual check before this increment. No browser walkthrough of the new monitoring screen, labelled-footage accuracy evaluation, restore drill, or institutional acceptance was performed. The prototype's four-sighting draft threshold and fine formula remain undocumented by the original PDF and need supervisor/committee review before being treated as project requirements or departmental rules.

**Scope-document reconciliation (30 November 2026):** The supplied `GovTrack_ScopeDocument.pdf` was checked directly (26 pages; sections 7.1-7.2, 9.1-9.18, 10, 13 and 14). The active target is its original 18 modules and inclusion/exclusion lists, not the separately documented Scope v2 proposal. That reconciliation recorded **64/90 (71.1%)** before the 7 December predictive-watch increment; it did not claim new implementation or runtime validation. Section 7.1 capabilities are represented across those module assessments and the cross-cutting notification/deployment notes. Section 10 model adaptation and the specified datasets are not evidenced as completed: pretrained models are used, but training pipelines, labeled datasets and accuracy/drift reports remain outstanding. The exclusions in section 7.2 are intentionally out of scope and are not counted as gaps. The PDF's institutional-support and possible-pilot statements are proposed context, not evidence of a confirmed partnership, authorized data access or deployment.

**Recommended next steps against the original scope:** (1) establish a reproducible current baseline: full backend regression, frontend build, migration head, service health and a browser walkthrough of the core workflow; (2) finish incident grouping and review so repeat sightings do not become independent enforcement events, then retire sighting-count draft eligibility from any operational path; (3) complete the supervised case lifecycle: explanation/appeal intake, independent approval, reliable notice dispatch, acknowledgment and audit history; (4) measure detection, tracking and ANPR on permissioned, labeled representative footage, report accuracy/abstention and add model monitoring before claiming AI performance; (5) validate VIMS contracts, policy rules, fine/notice process and recipient roles with authorized stakeholders before enabling institutional decisions or external dispatch; (6) complete recovery, retention, access-control and deployment acceptance for a bounded pilot. Keep pilot/institutional acceptance marked pending until supported by actual approval and evidence. Do not spend effort on section 7.2 exclusions for the initial implementation.

## Scope v2 proposal map (parked pending supervisor and committee review)

| Revised module | Current status | Existing foundation | Main gap before acceptance |
|---|---|---|---|
| M01 Registry and VIMS reconciliation | Partial | Stable vehicle IDs, offline imports, preview, source revisions, conflict checks | Authorized source contract, office/person/allocation mapping, effective/recorded history, completeness and steward approval |
| M02 Policy and entitlement administration | Not started as scoped | Generic versioned risk/compliance policies | Source-clause registry, entitlement criteria, exceptions/precedence, effective intervals and independent activation approval |
| M03 Allocation, transfer and custody | Not started | Vehicle/assignment records | Allocation orders, handovers, reported holder, loan/transfer history and separate physical possession state |
| M04 Duty and movement-record reconciliation | Partial foundation | Imported assignments/duty slips, capture-time duty checks, geofence/route review | Approved source semantics, requisition/exception workflow and no-permission inference protection across the new case model |
| M05 Vehicle observation and identification | Partial | Camera registration, live/video ingestion, timestamp provenance, OCR review, local tracks, evidence, replay cache | Passage grouping, multi-frame quality aggregation/abstention, trusted device clocks/credentials, labelled evaluation |
| M06 Recall and retrieval management | Not started | Last-observed sightings and generic case infrastructure | Approved recall, due dates, notices, stays/extensions, assignment/follow-up, inspection and verified physical receipt/closure |
| M07 Temporal compliance reconciliation | Partial foundation | Generic compliance decisions, VIMS freshness gates and append-only source reassessments | Entitlement/allocation/custody/return evaluation, dependency index, correction propagation and reproducible bitemporal outcomes |
| M08 Administrative cases and decisions | Partial foundation | Case approvals, audit, archived PDFs, source-review holds, incident grouping/review | Clarification/response/objection intake, correct administrative document types, delegated authority and policy-controlled decisions |
| M09 Evidence custody and decision audit | Partial | Evidence capture, file hashes, review and ZIP export, audit events | Original-media manifest/custody, immutable review/access history, retention/holds, reproducible restore/export validation |
| M10 Notices, deadlines and follow-up | Partial foundation | Durable outbox for supervisory review alerts; manual case dispatch | Transactional notice jobs for administrative actions, distinct delivery/ack/service states, approved deadlines/reminders, retry safety |
| M11 Oversight reporting and quality monitoring | Partial | Dashboard, reports, risk alerts and confidence review | Holdings/returns/receipt/source completeness metrics, labelled recognition quality, camera/clock/queue/storage health |
| M12 Access and operational security | Partial | Authentication, roles, department scoping, session revocation, camera account admission | Action-specific time-bounded delegation, explicit cross-department oversight, device credentials, recusal, MFA/privileged controls and tested object security |

Statuses describe code foundations, not successful institutional use. “Not started” means no meaningful implementation of that revised workflow was identified; it does not mean the project or old feature is absent.

## Safe migration order

1. Baseline the code, migration head, sanitized data, current APIs, and regression failures before changing schemas.
2. Implement M01 data contracts and M02 approved-rule/version model before deciding entitlement discrepancies.
3. Add M03 allocation and custody histories separately; do not infer possession from an allocation ending.
4. Build M06 retrieval states and M08 explanation/decision flow using action-specific delegation; no fine or retrieval action is active without approved authority.
5. Adapt M05 passage records and M07 temporal reconciliation behind compatibility adapters; retain old IDs and mark historical time/source trust accurately.
6. Reuse M09 hashes/cases but add manifests, correction/access history, retention, holds and restore tests before operational evidence claims.
7. Complete M10 transactional notices and M11 definitions before enabling external workflow; keep provider acceptance distinct from acknowledgment/service.
8. Expand M12 permissions, then route a single synthetic/authorized source in shadow mode. Do not dual-run old count rules and new reconciliation into actions.
9. Cut over only after scenario acceptance; roll back application routing without destructive schema downgrade or rewriting historical cases.

The map and sequence above are retained for consideration if Scope v2 is approved; they are not the current implementation plan. The original-scope assessment and milestone log below remain the active tracking baseline.

---

## Active original-scope 18-module assessment

The material below tracks the active original scope and its 18 modules. The separate v2 map above is a proposal only and takes no precedence until reviewed and approved by the supervisor and FYP committee.

## Latest delivery and validation snapshot

**9 December 2026 — selective evidence image retention.** New routine accepted ANPR reads and no-plate vehicle frames retain event, recognition and sighting metadata without writing plate crops, detection snapshots or evidence frames. Reads needing identity review and saved registered-vehicle violation or unresolved-compliance findings still retain verifiable images. Historical files and evidence rows remain unchanged. Module 9.14 moves from 4/5 to 3.5/5 because the original all-event image archive requirement is deliberately no longer met; the current overall estimate is **66.5/90 (73.9%)**. The isolated PostgreSQL suite passed **195/195 tests** and the frontend production build passed. Physical camera and browser verification of this change remain manual checks.

**9 December 2026 — read-only AI model monitoring.** Module 9.18 moves from 1.5/5 to 2.5/5 (50%) for confidence distributions by camera and a limited detector/OCR model-version inventory. The original-scope estimate increases from 66/90 to **67/90 (74.4%)**. The page reports stored frame, detection, OCR, and review counts with bounded windows and explicit incomplete-sample warnings. It marks accuracy as `NOT_MEASURED`; no drift or calibrated performance is claimed. See [module 9.18](09-18-ai-model-monitoring.md). The isolated PostgreSQL regression passed **193/193 tests**, the frontend production build passed, and live API role checks returned 200/200/403 for administrator/auditor/transport officer. Browser interaction with the new screen and labelled-footage evaluation remain pending.

**7 December 2026 — predictive misuse watch and rebuilt-image validation.** Module 9.12 moves from 0/5 to 2/5 (40%), raising the original-scope estimate from 64/90 to **66/90 (73.3%)**. The watch uses confirmed review incidents, distinct incident days, a two-window trend, repeated criteria and an insufficient-history state. It is read-only and does not represent a calibrated forecast. See [module 9.12](09-12-predictive-misuse-analytics.md). The rebuilt backend image passed **191/191 tests** against an isolated PostgreSQL schema, including two predictive unit tests. The frontend production build passed. Backend/database were healthy, the alert worker started, migration head was `0013_review_incidents`, and the new API returned 401/200/404 for unauthenticated/authorized/missing-vehicle checks. Browser interaction, restore, labelled-footage accuracy and institutional policy validation remain outstanding. The host could not bind port 8000, so the ignored local `.env` sets `BACKEND_PORT=18000`; the frontend remains on port 15173 in this environment.

**Later 7 December UI/mobile/bridge check:** The final backend image again passed **191/191 isolated PostgreSQL tests** after the bridge client change. The frontend Vite/TypeScript build passed with bundled local Tailwind CSS; npm audit reported zero vulnerabilities. The mobile scanner script and bridge server passed JavaScript syntax checks. HTTP checks returned 200 for dashboard, backend health, mobile page and bridge status; the bridge was reachable from the backend and showed `SCAN_QR` while unpaired. These are service and code checks, not a physical-phone camera test, a linked WhatsApp send, or a browser visual walkthrough. See the [demo runbook](../demo-runbook.md).

| Increment | Implemented | Recorded validation |
|---|---|---|
| Observation provenance, 19 November | Capture/receipt/processing metadata, shared live/video ANPR evidence and review-only uploads | 173 backend tests plus a final seven-test focused rerun; Docker frontend build |
| Camera registration and replay, 19 November | Department/account admission, camera snapshots, identical-byte replay cache and failed-import resume | 179 backend tests plus six final focused checks; Docker frontend build; migration `0011_camera_registry` |
| Source-change review, 22 November | Append-only reassessments/decisions, dashboard queue, stale approval invalidation and case/notification holds | 187-test full regression run, then 16 focused checks and nine source-review checks after subsequent fixes; Docker frontend build; migration `0012_source_reassessment` |

The final focused checks followed the full regression run; a full-suite rerun on the final revision is not recorded. At the latest deployment check, Alembic reported no pending schema changes and backend/frontend were healthy. These are historical validation results, not a fresh 24 November service-health check. Real VIMS acceptance, physical camera/clock trust, labelled-footage accuracy and browser-driven workflow validation remain pending.

## Scoring method

The scope supplies no numerical weights. This review weights each of the 18 modules equally and divides each into five requirement groups, listed in the scorecard below. A group earns **1 point** for meaningful implementation, **0.5 points** for a limited implementation or supporting foundation with material gaps, and **0 points** when no meaningful implementation was found.

Each module has a maximum of 5 points. Overall coverage is **66.5 / 90 x 100 = 73.9%**. Module percentages equal earned points divided by 5. These are review estimates based on code and available tests, not measured end-to-end acceptance results. Equal weighting makes the calculation reproducible but does not imply equal development effort. Requirements repeated across scope sections are assessed through their corresponding modules rather than counted again. This review inspected current source and existing test cases; it did not rerun a field-camera or institutional acceptance test.

The previous tracker marked 9.1, 9.3, and 9.14 “Completed for prototype.” Those labels described narrower demonstration workflows. Their full scope gaps are now explicit.

## Module assessment

| Module | Name | Status | Coverage | Implemented behavior | Main remaining scope work |
|---|---|---|---:|---|---|
| 9.1 | Vehicle Detection Engine | Substantial implementation | 90% | YOLO11 boxes, four vehicle classes, per-frame counts, checkpoint crossings, registered live/video ingestion and shared ANPR/evidence handoff | Validated physical-vehicle counts, trusted device clocks and representative model evaluation |
| 9.2 | Vehicle Tracking Engine | Partial | 50% | Persistent per-camera track IDs, observation history, configured line crossings, reviewed plate candidates and confirmed cross-camera links | Validated multi-object tracking, automatic cross-camera reidentification and route reconstruction |
| 9.3 | ANPR Engine | Substantial implementation | 80% | Live/video plate detection, generic OCR, confidence/format filtering, correction suggestions, crops and manual identity review; recorded uploads remain review-only | Localization constrained to vehicle regions, adapted OCR and representative accuracy evaluation |
| 9.4 | Vehicle Verification Engine | Partial | 40% | Trusted VIMS attribute snapshot, conservative detected-type comparison, officer-assisted make/model/color comparison and confirmed mismatch risk queue | Trained appearance verification, labelled accuracy evaluation, full historical source replay and validated plate-swap detection |
| 9.5 | VIMS Synchronization Engine | Partial | 50% | Offline exchange contract, atomic department/vehicle/driver/assignment/duty-slip imports, source identities, preview, conflicts, history and CLI | Institutional schema mapping and acceptance, live API connector, periodic database synchronization and read-only view adapters |
| 9.6 | Vehicle Digital Twin Module | Substantial implementation | 90% | Stable-ID profile API/UI, current registry, historical source/duty context, linked capture/compliance/evidence/risk/task history, movement trail, search, pagination and refresh | Unlinked/no-plate detection identity and complete immutable historical state remain unavailable |
| 9.7 | Compliance Rules Engine | Partial | 70% | Recurring hours, approved route dates, areas, polygons, capture-time assignment/duty checks and audited duty resolution | Full observed-officer checks, automated contextual destination checks and vehicle integrity |
| 9.8 | Geofencing Engine | Substantial implementation | 90% | Configurable authorized/restricted polygons, plate and department filters, assignment/duty gates, approved route policies and compliance outcomes | GPS accuracy buffers, road-network routes, institutional camera-ownership validation and map UI |
| 9.9 | Duty Slip Verification Engine | Substantial implementation | 80% | Historical source lookup, coverage/freshness and duty checks, officer resolution, append-only source reassessments and reviewer decisions with case/delivery holds | Approved exception/precedence catalogue, institutional source-correction procedure and automatic destination/context matching |
| 9.10 | Risk Assessment Engine | Substantial implementation | 90% | Versioned configurable policies, bounded history, severity/context factors, route-overlap suppression, persistent assessments, officer review tasks and queued High/Critical supervisory alerts | Distinct reviewed-incident recurrence, institutionally accepted temporal source context and additional compliance/verification inputs; formal challan approval remains separate |
| 9.11 | Movement Intelligence Engine | Substantial implementation | 80% | Vehicle-specific trail, approved route comparison, restricted visits, corridor boundary crossings, checkpoint order findings and audited human reviews | Real-footage accuracy, automatic identity, proactive alerts and predictive analytics feed |
| 9.12 | Predictive Misuse Analytics Engine | Partial | 40% | Read-only 30-day watch from human-confirmed incidents: distinct-day recurrence, rising trend, repeated criteria, supporting incident IDs and insufficient-history abstention | Movement anomalies, trained/calibrated forecast, representative evaluation and proactive intervention workflow |
| 9.13 | Executive Dashboard Module | Substantial implementation | 90% | Dedicated overview, date/department filters, current fleet and historical department activity, daily trends, risk distribution, officer alert acknowledgment and count-derived enforcement stages | Duty/trip-based departmental utilization; formal issuance statistics depend on 9.15 |
| 9.14 | Evidence Management Module | Partial implementation | 70% | Selective review/case frames and crops, metadata-only routine reads, explicit time/source provenance, case links, review, SHA-256 checks and ZIP export | All-event image archive deliberately removed; complete immutable evidence/review history, trusted capture provenance and validated retention/recovery |
| 9.15 | Digital Challan Module | Substantial implementation | 90% | Stable-ID drafts, independent approval, evidence/hash checks, immutable issued PDFs, officer-recorded appeals, cancellation, case history and source-review holds | Replace sighting-count eligibility with reviewed incidents; institutional process/fine validation, direct appellant intake, payment and resilient external dispatch |
| 9.16 | Reporting and Audit Module | Substantial implementation | 90% | On-demand daily/weekly/monthly JSON, CSV and PDF reports; department filters; authenticated reports/audit screens; transactional changes, access outcomes, alert outbox/history and append-only protections | Scheduled report delivery, external audit retention and external recipient receipt confirmation |
| 9.17 | Authentication and RBAC Module | Substantial implementation | 90% | Four roles, department query isolation, capture-time ownership, registered camera department/account restrictions, session lifecycle and protected APIs/images/exports/WebSockets | MFA, delegated departments, PostgreSQL row-level security, physical device credentials and device-specific sessions |
| 9.18 | AI Model Monitoring Module | Partial | 50% | Stored confidence/model metadata and thresholds, low-confidence ANPR review, bounded confidence distributions and review counts by camera, and detector/OCR model-version inventory | Independently labelled OCR and detection accuracy, drift/calibration, per-model performance comparison and broader human review |

### Requirement group scorecard

Each row lists all five groups. Numbers in parentheses retain the 15 November baseline credits, subject to the validation limits below. In particular, occurrence-frequency and automatic-draft credit describe prototype functionality; they do not establish distinct offences or approved enforcement policy.

| Module | Five requirement groups and credits | Earned / 5 |
|---|---|---:|
| 9.1 | Live/recorded ingestion (1); localization (1); classification/multiple detections (1); checkpoint counting (1); tracking/ANPR handoff (0.5) | 4.5 |
| 9.2 | Consecutive-frame identities (1); multi-object tracker (0.5); cross-camera identities (0.5); movement reconstruction (0); downstream correlation (0.5) | 2.5 |
| 9.3 | Vehicle-region plate localization (0.5); adapted OCR (0.5); confidence/quality filtering (1); correction/validation (1); crop archiving (1) | 4 |
| 9.4 | Registered attribute storage foundation (0.5); coarse type verification (0.5); assisted make/model/color verification (0.5); plate-swap/mismatch detection (0); confirmed mismatch risk queue (0.5) | 2 |
| 9.5 | Offline vehicle exchange (0.5); department exchange (0.5); driver exchange (0.5); duty exchange (0.5); offline adapter/CLI, pending institutional connectors (0.5) | 2.5 |
| 9.6 | Registry profile (1); linked detection history aggregation (0.5); compliance history aggregation (1); VIMS/duty aggregation (1); unified updated profile (1) | 4.5 |
| 9.7 | Hours/approved dates (1); area/geofence checks (1); assignment existence/context checks (1); integrated duty-slip checks (0.5); vehicle integrity checks (0) | 3.5 |
| 9.8 | Configurable polygons (1); location evaluation (1); compliance outcomes (1); vehicle-assignment configuration (0.5); department/duty/approved-route configuration (1) | 4.5 |
| 9.9 | Active duty lookup (1); validity check (1); area/assisted destination match (0.5); approved period (1); assisted purpose/context and violation output (0.5) | 4 |
| 9.10 | Four classifications (1); category/severity scoring (1); occurrence frequency (1); assignment/historical-profile context (0.5); risk-driven enforcement routing (1) | 4.5 |
| 9.11 | Cross-checkpoint sequences (1); route deviations (1); unauthorized visits (0.5); boundary crossings (1); abnormal patterns and analytics feed (0.5) | 4 |
| 9.12 | Historical patterns (0.5); recurring behavior identification (1); escalating profiles (0.5); movement anomalies (0); predictive intervention flags (0) | 2 |
| 9.13 | Compliance summaries (1); departmental usage (0.5); active alert management (1); challan-stage statistics (1); executive risk/trend interface (1) | 4.5 |
| 9.14 | All-event image archive (0, deliberately removed); OCR/camera metadata (1); case links (1); review/retrieval/export (1); immutable evidence records (0.5) | 3.5 |
| 9.15 | Automatic linked drafts (1); designated review/approval (1); formal issuance (1); officer-recorded appeals (0.5); status/archive/action history (1) | 4.5 |
| 9.16 | Periodic reports (1); operational/compliance analysis (1); structured reports (1); system-wide audit (1); administrative/enforcement history (0.5) | 4.5 |
| 9.17 | Token authentication (1); session management (1); four-role separation (1); authorization across interfaces (1); department scoping (0.5) | 4.5 |
| 9.18 | Confidence-distribution monitoring (1); OCR accuracy (0); drift detection (0); limited multi-model inventory (0.5); low-confidence human review (1) | 2.5 |
| **Total** | **18 modules, 90 possible points** | **66.5 / 90** |

## Implementation evidence

| Modules | Source evidence and existing documentation |
|---|---|
| Recent ingestion controls | [Observation provenance](../../backend/observation.py), [camera registry and replay ledger](../../backend/camera_registry.py), [camera UI](../../frontend/src/components/CameraRegistryPanel.tsx), [provenance tests](../../tests/test_observation_time.py), [camera/replay tests](../../tests/test_camera_registry.py) |
| Source-change review | [Reassessment store](../../backend/reconciliation.py), [review UI](../../frontend/src/components/SourceReassessmentPanel.tsx), [source-review tests](../../tests/test_source_reassessment.py), [migration 0012](../../migrations/versions/0012_source_reassessment.py), [delivery guard](../../backend/alert_worker.py) |
| 9.1-9.3 | [Detector](../../backend/detectors.py), [frame/video/review APIs](../../backend/main.py), [tracking and line geometry](../../backend/tracking.py), [checkpoint/link storage](../../backend/tracking_store.py), [plate text rules](../../backend/anpr.py), [Live Camera](../../frontend/src/pages/LiveCameraPage.tsx), [tracking controls](../../frontend/src/components/TrackingPanel.tsx), [ANPR Review](../../frontend/src/pages/ANPRReviewPage.tsx), [9.1 details](09-01-vehicle-detection-engine.md), [9.2 details](09-02-vehicle-tracking.md), [9.3 details](09-03-anpr-engine.md) |
| 9.11 | [Movement read model](../../backend/movement.py), [API](../../backend/movement_api.py), [profile panel](../../frontend/src/components/MovementTrailPanel.tsx), [tests](../../tests/test_movement.py), [module guide](09-11-movement-intelligence.md) |
| 9.5-9.6 | [Database registry and summaries](../../backend/storage.py), [registry schemas](../../backend/models.py), [Authorized Vehicles](../../frontend/src/pages/AuthorizedVehiclesPage.tsx), [Spotted Vehicles](../../frontend/src/pages/SpottedVehiclesPage.tsx) |
| 9.6 | [Read model](../../backend/digital_twin.py), [API](../../backend/digital_twin_api.py), [profile screen](../../frontend/src/pages/VehicleProfilePage.tsx), [tests](../../tests/test_digital_twin.py), [module guide](09-06-vehicle-digital-twin.md) |
| 9.4 | [Comparison and review store](../../backend/vehicle_verification.py), [API](../../backend/verification_api.py), [Digital Twin panel](../../frontend/src/components/VehicleVerificationPanel.tsx), [tests](../../tests/test_vehicle_verification.py), [module guide](09-04-vehicle-verification.md) |
| 9.4-9.5 foundation | [VIMS contract](../../backend/vims_schema.py), [transactional sync](../../backend/vims_store.py), [API](../../backend/vims_api.py), [migration](../../migrations/versions/0002_vims.py), [VIMS screen](../../frontend/src/pages/VimsPage.tsx), [module guide](09-05-vims-synchronization.md) |
| 9.7/9.9 integration | [Duty rules](../../backend/duty_verification.py), [lookup/review persistence](../../backend/duty_store.py), [API](../../backend/duty_api.py), [duty controls](../../frontend/src/components/DutyManagement.tsx), [module guide](09-09-duty-slip-verification.md) |
| 9.7-9.10 | [Risk engine](../../backend/risk_engine.py), [risk persistence/routing](../../backend/risk_store.py), [database/risk guide](../database-and-risk.md), [Compliance/risk](../../backend/compliance_engine.py), [geofence rules](../../backend/geofencing.py), [zone APIs](../../backend/main.py), [Geofences](../../frontend/src/pages/GeofencesPage.tsx), [compliance/risk details](09-07-compliance-and-risk.md), [geofencing details](09-08-geofencing.md) |
| 9.13 | [Dashboard aggregation](../../backend/dashboard.py), [Executive overview](../../frontend/src/pages/ExecutiveDashboardPage.tsx), [dashboard tests](../../tests/test_dashboard.py), [module details](09-13-executive-dashboard.md) |
| 9.14-9.15 | [Evidence/challan/notification APIs](../../backend/main.py), [case persistence and PDFs](../../backend/challan_store.py), [Evidence](../../frontend/src/pages/EvidencePage.tsx), [Violations](../../frontend/src/pages/ViolationsPage.tsx), [Challans](../../frontend/src/pages/ChallansPage.tsx), [evidence details](09-14-evidence-management.md) |
| 9.16-9.17 | [Department query rules](../../backend/access.py), [accounts/reports/audit API](../../backend/governance_api.py), [audit hooks](../../backend/audit.py), [migration](../../migrations/versions/0005_department_access.py), [User access/Reports/Audit screens](../../frontend/src/pages/GovernancePages.tsx), [RBAC details](09-17-authentication-and-rbac.md), [report details](09-16-reporting-and-audit.md) |
| 9.18 | [Model monitoring](../../backend/model_monitoring.py), [screen](../../frontend/src/pages/ModelMonitoringPage.tsx), [tests](../../tests/test_model_monitoring.py), [module guide](09-18-ai-model-monitoring.md), [ANPR confidence review](../../backend/anpr.py) |
| 9.15 | [Case store](../../backend/challan_store.py), [API](../../backend/challan_api.py), [issued PDF](../../backend/challan_pdf.py), [migration](../../migrations/versions/0004_challans.py), [register UI](../../frontend/src/pages/ChallansPage.tsx), [tests](../../tests/test_challan_workflow.py), [module guide](09-15-digital-challan.md) |

“No implementation found” conclusions were based on backend modules/routes, frontend pages, data schemas, tests and repository searches. UI labels, generic data fields and proposed documentation were not treated as completed engines.

## Historical coverage snapshot (before the 7 December increment)

- **Full scoped module completion:** 0 of 18.
- **Substantial implementation (80% or above):** 12 modules (9.1, 9.3, 9.6, 9.8-9.11, 9.13-9.17).
- **Partial, including foundation only:** 5 modules (9.2, 9.4, 9.5, 9.7, 9.18).
- **Not started:** 1 module (9.12).
- **Some implementation:** 17 / 18 = 94.4%. This measures breadth, not completion.

## Additional scope findings

These qualify the module estimate; they are not additional weighted modules.

1. **Notifications are partial.** A Docker worker can now send automatic High/Critical supervisory review emails from a durable outbox, and the dashboard tracks provider outcome and human acknowledgment. Delivery is disabled until `ALERT_DELIVERY_ENABLED=true` and SMTP plus department supervisors are configured. Existing formal warning/challan sending remains officer-triggered. WhatsApp automation, recipient receipt confirmation, ambiguous-send reconciliation and broader warning delivery audit remain outstanding. See [the alert workflow](automated-supervisory-alerts.md).
2. **The challan workflow is implemented as a prototype.** Draft generation currently uses a fourth confirmed, dated observation and a formula-based amount. The original scope does not define this threshold or amount, so they must be treated as implementation assumptions pending supervisor/committee review and departmental procedure validation. Independent approval, evidence checks, archived documents, source-review holds, appeals and payment/delivery limitations are tracked in module 9.15.
3. **Tracking is an initial per-camera implementation.** Consecutive detections receive track IDs; configured lines count a track once per checkpoint revision. Cross-camera links require accepted plates and administrator confirmation. Recorded observations now distinguish declared/unknown capture time from receipt/processing time; legacy track timestamps retain processing-time semantics. Sampled-video totals still sum detections per frame. Identical-byte video replay is suppressed, but physical passage/incident grouping, live transport deduplication and real-footage tracking accuracy remain unvalidated.
4. **Live and sampled-video evidence share an ingestion path.** Plate evidence and no-readable-plate vehicle context are archived with source/time metadata and camera registration snapshots. Recorded uploads remain review-only, including after plate acceptance. SHA-256 checks image integrity; source reassessments and decisions have application-level append-only protection. This does not make all evidence metadata/review fields immutable or establish trusted physical capture time.
5. **Access control includes registered-camera admission.** Middleware protects operational APIs, image routes and WebSockets. PostgreSQL users/sessions and department isolation remain in place. Camera registration binds department, area, location and permitted administrator accounts; inactive/unregistered cameras are rejected. Registration does not authenticate a physical device. MFA, database row-level security, delegated departments and device credentials remain absent.
6. **Model training/evaluation remains outstanding.** Section 10 proposes adapted detection/plate/OCR/verification models and four datasets. Code uses general `yolo11n.pt` and `cct-xs-v2-global-model`. Corresponding training pipelines, curated datasets, ground-truth accuracy reports and verification classifiers were not found. Business-logic tests do not establish AI accuracy or throughput.
7. **PostgreSQL migration is implemented and deployed in Docker.** Alembic, transactional legacy import, persistent users, relational event/evidence links and versioned risk records are in place. Original CSV/JSON files and image paths are retained. Audit covers application changes and access outcomes with append-only protections. External audit retention and a validated encrypted deployment remain outstanding. No model accuracy or institutional pilot acceptance was established by this work.

Section 7.2 exclusions were respected: no penalty was added for citywide infrastructure, onboard GPS tracking hardware, face/driver identity recognition, national registry integration, a field-officer mobile app, blockchain, gate control or production SLA/internet-scale deployment. Browser-supplied GPS can support polygon checks without excluded onboard trackers.

## Database/risk milestone validation: 6 October 2026

The database/risk milestone increased this rubric from **31/90 (34.4%) to 33/90 (36.7%)**: 9.10 gained 1.5 points and 9.17 gained 0.5. PostgreSQL is a shared foundation rather than an additional section-9 module, so it was not awarded a separate arbitrary percentage.

**49 backend tests passed in Docker against an isolated PostgreSQL schema.** The frontend TypeScript/Vite production build passed. Backend and frontend images were rebuilt and activated; PostgreSQL and the backend report healthy.

| Test group | Passed | Coverage |
|---|---:|---|
| Existing eight backend suites | 32 | ANPR, authentication, escalation, compliance, geofencing, evidence, manual review and detection persistence |
| `tests/test_database_and_risk.py` | 14 | Import repeatability/rollback, relationships, plate correction, recurrence windows, policy versions, context, routing, transaction failure and restart-safe duplicates |
| `tests/test_risk_api.py` | 3 | Policy authorization/validation/version conflicts, protected legacy routes and database geofence CRUD |
| **Total** | **49** | **Passed** |

The live migration imported **105 vehicles, 294 frame events, 70 recognitions, 18 detections, 3 government sightings, 50 evidence records and 1 geofence**, preserving source IDs and image paths. Seven import ledger entries track source counts/checksums. A backend restart retained all counts; the repeat import reported all seven sources already imported with unchanged checksums. Live login, registry, evidence image, geofence, statistics, risk and dashboard HTTP checks passed. Four demo users and the initial risk policy were seeded. Historical scores were preserved; new-policy risk tasks are created for subsequent qualifying detections rather than fabricated for old records.

```powershell
docker compose run --rm --no-deps backend python -m backend.test_runner --postgres
docker compose run --rm --no-deps frontend npm run build
docker compose exec -T backend python -m backend.database_report
```

The test runner uses a disposable PostgreSQL schema and temporary images. These tests establish application/migration behavior, not model inference accuracy. No external notifications were sent. See [database and risk documentation](../database-and-risk.md) for schema, operational commands and remaining dependencies.

## Executive dashboard milestone: 6 October 2026

Module 9.13 increased from **2.5/5 (50%) to 4.5/5 (90%)**, bringing overall coverage from **33/90 (36.7%) to 35/90 (38.9%)**. Department activity earns partial usage credit because actual duty/trip utilization needs additional data. The existing challan-statistics credit represents count-derived stages; the dashboard explicitly calls these review eligibility rather than formal issuance. No additional credit is assigned to 9.15 or 9.16 for this dashboard work.

The default Overview tab now provides date/department filters, current fleet and historical activity, risk distribution, daily counts and trends, and role-controlled acknowledgment of prioritized officer alerts. Historical department attribution and vehicle identity survive registry changes. The API uses existing PostgreSQL tables and requires no migration. See [module 9.13](09-13-executive-dashboard.md) for definitions, dependencies and commands.

**57 backend tests passed against isolated PostgreSQL**, including **8 dashboard tests** for dates, department attribution, missing context, prior-history escalation, alert ordering/limits/permissions, legacy scores and archived/renamed vehicles. The preceding 49 database/risk and existing behavior tests also pass. The frontend TypeScript/Vite production build passed.

The rebuilt Docker services were activated successfully. Live authenticated dashboard, department filtering, full-year aggregation, frontend page/module delivery and frontend API proxy checks passed using the existing records (105 registered vehicles, 18 saved detections, 3 government sightings). No browser-driven visual/interaction test was run.

## VIMS foundation milestone: 7 October 2026

Module 9.5 gains **2.5/5 (50%)** for offline vehicle, department, driver and duty exchange plus the adapter foundation. Each group receives partial credit because the exchange contract has been tested with fixtures rather than an institutional VIMS schema; the three scoped external integration approaches are not all implemented. Module 9.4 gains **0.5/5 (10%)** for imported attribute storage, with no verification model or mismatch decision. Total coverage increases from **35/90 (38.9%) to 38/90 (42.2%)**. Imported duty storage receives no separate 9.9 credit because detection-time verification is still absent.

**74 backend tests passed against isolated PostgreSQL**, including **17 VIMS tests**, and the TypeScript/Vite production build passed. The tests cover read-only previews, entity references, complete-batch rollback, failed-run history, idempotency, source ownership, explicit local adoption, plate changes with historical links, stale previews/exports, assignment overlaps, duty periods, cancellations, registry edit protections, request limits and all four API roles.

Docker backend/frontend images were rebuilt and activated. Migration **0002_vims** is deployed; `alembic check` reports no pending schema operations. Existing counts remained unchanged: 106 vehicles, 17 departments, 394 frame events, 105 recognitions, 36 detections, 6 government sightings and 85 evidence rows. Existing users, geofences, legacy import ledger and risk records were preserved. Live authenticated preview, sample download and frontend proxy/module delivery passed. VIMS tables remain empty until an administrator imports a source; the sample was previewed only. No browser-driven visual/interaction test was run.

See [module 9.5](09-05-vims-synchronization.md) for all APIs, code locations, contract rules and Docker commands. The subsequent duty-verification milestone is described below.

## Duty-verification milestone: 7 October 2026

Module 9.9 gains **4/5 (80%)** and integrated assignment/duty checks add **1 point** to 9.7, which reaches **2.5/5 (50%)**. Overall coverage becomes **43/90 (47.8%)**. Destination and purpose/context retain partial credit because source destination labels lack automatic geocoded matching and purpose needs officer evidence. Coverage confirmation protects against treating an incomplete offline export as proof of missing authorization. No additional risk-module credit is assigned merely for receiving these new criteria.

**93 backend tests passed against isolated PostgreSQL**, including **19 duty-verification tests** and the preceding 74 tests. The frontend TypeScript/Vite build passed. Coverage includes time boundaries, stale/future exports, cancellation history, conflicting slips, source-revision invalidation, persisted snapshots, role checks, risk/route overlap, audited officer resolution, and actual live-upload/manual-ANPR endpoint workflows with detector inference stubbed. These tests do not establish model accuracy.

Docker backend/frontend services are healthy. Migration **0003_duty_verification** is applied and `alembic check` reports no pending operations. Existing counts remained 106 vehicles, 17 departments, 394 frame events, 105 recognitions, 36 detections, 6 government sightings and 85 evidence records; users, geofences, imports and risk records were also preserved. Read-only live login, duty endpoints, missing-source REVIEW behavior, frontend proxy and module delivery passed. No sample records, source coverage attestations or duty reviews were added to the live database. Browser-driven interaction testing was not performed.

See [module 9.9](09-09-duty-slip-verification.md) for APIs, rules, source-coverage setup and the remaining limitations.

## Digital Twin milestone: 8 October 2026

The latest completed milestone is described in [9.6 Vehicle Digital Twin](09-06-vehicle-digital-twin.md). Module 9.6 increases from **2/5 (40%) to 4.5/5 (90%)**, bringing overall coverage from **43/90 (47.8%) to 45.5/90 (50.6%)**. Linked detection history retains half credit because unknown/no-plate identities and movement tracking are unresolved. Other module scores are unchanged.

**103 backend tests passed against isolated PostgreSQL**, including **10 Digital Twin tests**, and the frontend TypeScript/Vite production build passed. New tests cover empty/missing source states, future exports, half-open duty periods, plate correction/archive/history preservation, capture-time department attribution, independent timeline pagination/totals, unrelated-vehicle isolation, direct/recognition evidence relationships, risk/tasks/reviews, live aggregation and authenticated API validation. No browser-driven interaction or visual test was run.

The rebuilt backend/frontend containers are active and the backend is healthy. Live authenticated ID/plate profile requests, historical sighting reference resolution, missing-source REVIEW behavior, frontend proxy and page-module delivery passed; unauthenticated reads return 401. Database counts remained unchanged at 106 vehicles, 17 departments, 394 frame events, 105 recognitions, 36 detections, 6 government sightings and 85 evidence records. All other table counts were unchanged as well. No live sample import, duty confirmation, external notification or new migration was performed.

## Digital Challan milestone

The subsequent Digital Challan milestone increases 9.15 from **1.5/5 (30%) to 4.5/5 (90%)**, bringing overall scope coverage to **48.5/90 (53.9%)**. Appeals receive half credit for the officer-recorded workflow; independent appellant submissions/attachments remain absent. No extra score was assigned to adjacent modules for consuming the case data.

**118 backend tests passed against isolated PostgreSQL**, including **15 new challan workflow tests** and an updated automatic-draft/evidence regression. The final frontend TypeScript/Vite build passed. Coverage includes idempotency, time/identity attribution, independent approval, stale fingerprints/versions, evidence review and tampering, transaction rollback, fixed PDF bytes, appeal/cancellation permissions, legacy-route bypass prevention and mocked notification outcomes. No actual external messages were sent. Browser-driven interaction testing was not performed.

Migration **0004_challans** is applied; `alembic check` reports no pending operations. Backend and database are healthy and the frontend is running. Read-only live checks passed for authenticated/unauthenticated case routes, the frontend proxy and new screen, Digital Twin, and actual issued-case statistics. Existing counts remained 106 vehicles, 6 government sightings, 85 evidence records, 394 frame events, 105 recognitions and 36 detections; other existing table counts were preserved. New case/event tables remain empty until eligible observations or explicit historical draft requests occur. Windows port reservations required changing host mappings: frontend **15173** (`FRONTEND_PORT`), PostgreSQL **15432** (`POSTGRES_PORT`); internal container ports remain 5173 and 5432.

## Vehicle-tracking milestone: 10 October 2026

Module 9.2 advances from **0/5 to 2/5 (40%)**, bringing this rubric to
**56.5/90 (62.8%)**. It adds persistent per-camera track IDs, one-to-one box
association, ordered observations, a plate-to-track reference, a unique-track count
for each recorded upload and administrator-only track APIs. Historical frame events
are preserved without fabricated track IDs. See [module 9.2](09-02-vehicle-tracking.md).

**136 backend tests passed against isolated PostgreSQL**, including three tracking
cases. The final association changes also passed six focused SQLite tests. The
frontend TypeScript/Vite production build passed. Migration `0006_vehicle_tracking`
is active and `alembic check` detected no drift. Existing live counts remained
unchanged, including 106 vehicles, 394 frame events, 105 recognitions, 36
detections, six government sightings and 85 evidence records. The new track tables
are empty until a fresh camera/video observation is processed. Live login/report
checks and track API role checks passed; no external notifications were sent.
Visual camera and labelled-video accuracy evaluation remain manual work.

## Checkpoint and cross-camera tracking milestone: 10 October 2026

Module 9.1 now earns **4.5/5 (90%)** for configured checkpoint counts; 9.2 earns **2.5/5 (50%)** for persistent per-camera tracks, line crossings and confirmed cross-camera links. Overall coverage rises from **56.5/90 (62.8%) to 57.5/90 (63.9%)**. A crossing is saved once per track and checkpoint revision, using the vehicle-box center moving across the configured finite line. Changing a checkpoint creates a new revision. Candidate cross-camera links require the same manually accepted plate on different live cameras, within the configured time window; an administrator must confirm each link. These links do not establish automatic identity or a reliable route.

**143 backend tests passed against an isolated PostgreSQL schema**, including seven new checkpoint, link, permission and synthetic-video tests. The TypeScript/Vite production build passed. Backend and frontend images were rebuilt and activated. A local database backup was taken before migration **0007_checkpoint_links**; `alembic check` reports no pending schema changes. The backend and database are healthy, the governance smoke test passed, and no external notifications were sent. The live database contains 106 vehicles, 424 frame events, 132 recognitions, 9 tracks, 12 observations and 112 evidence records after deployment. Checkpoints, crossings and cross-camera links remain at zero until configured and exercised. Labelled road footage and browser interaction have not yet been evaluated.

To check manually, sign in as administrator at **http://localhost:15173**, open **Live Camera**, enter a distinct camera ID and save a checkpoint line in the tracking panel. Place the line across the expected path of the vehicle-box center, select the travel direction and send a short sequence of frames in which one visible vehicle crosses it. The crossing total should increase once, while the same track can produce later observations without another count. Inspect `/api/checkpoint-crossings?camera_id=YOUR-CAMERA-ID` and `/api/vehicle-tracks` for saved details. Repeat with a recorded clip that has two vehicles or partial occlusion; note whether track IDs remain stable and whether the count matches visible crossings. For cross-camera linking, submit live frames to two camera IDs, manually accept matching plate reads in **ANPR Review**, then inspect the candidate in the tracking panel and confirm it as administrator. Test with an intentionally different plate and a gap beyond the time window; neither should produce a candidate. Use test data only.

## Movement trail milestone: 11 October 2026

The first 9.11 increment earns **0.5/5 (10%)** for a limited cross-checkpoint sequence view, raising estimated overall coverage from **57.5/90 (63.9%) to 58/90 (64.4%)**. It adds `GET /api/vehicles/{vehicle_id}/movement-trail` and a movement section on the Digital Twin page. The trail combines vehicle-FK sightings, checkpoint crossings tied to manually reviewed live tracks, and directly confirmed camera links. Cross-camera links are withheld from department officers pending camera-to-department ownership rules. No route violation or enforcement decision is generated from this trail. See [module 9.11](09-11-movement-intelligence.md) for evidence rules and manual checks.

**148 backend tests passed against an isolated PostgreSQL schema**, including five movement tests for reviewed anchors, confirmed links, conflicting vehicle identities, department isolation, authentication and date validation. The frontend TypeScript/Vite production build passed. Backend and frontend images were activated locally; the backend and database are healthy, `alembic check` reports no pending operations, and the governance smoke check passed. The read-only live movement smoke check returned two saved sightings for a linked vehicle through both the backend and frontend proxy. Existing data counts were preserved: 106 vehicles, 424 frame events, 132 recognitions, 9 tracks, 12 track observations, 6 government sightings and 112 evidence records. No new migration, sample movement write or external notification was made. Browser interaction and labelled-road-footage accuracy remain manual checks.

## Approved routes and movement findings milestone: 11 October 2026

Modules 9.7, 9.8 and 9.11 rise by 1, 1 and 3.5 points respectively. The estimate increases from **58/90 (64.4%) to 63.5/90 (70.6%)**. The route policy includes department and optional vehicle ownership, approval timestamp, dates and weekdays, ordered camera/area sequence, optional GPS corridor and assignment/duty requirements. Authorized and restricted polygons now support department-aware checks. Compliance evaluates approved dates with review as the default for missing context. A route finding requires reviewed identity evidence and is never an automatic challan. Officers can confirm or dismiss findings; actions are persisted and audited. See the module guides for the logical flow and manual checks.

**155 backend tests passed against isolated PostgreSQL**, including seven new route, geofence, compliance, movement and access tests. The final TypeScript/Vite production build passed. A backup was saved as `data/just-meter-before-approved-routes-20261011.dump` before migration `0008_approved_routes`; `alembic check` reports no pending operations. Backend and database are healthy. Read-only governance, movement and route API/proxy smoke checks passed. Live counts remain 106 vehicles, 424 frame events, 132 recognitions, 9 tracks, 12 track observations, 6 government sightings and 112 evidence records. The new route and alert review tables are empty until an administrator configures routes and test sightings qualify. No external notifications were sent. Browser interaction and labelled-road-footage accuracy remain manual checks.

To test manually at **http://localhost:15173**, sign in as administrator, open **Geofences**, create an authorized polygon for a test department and an approved route for a test vehicle. Set a short current validity window, ordered camera IDs and a corridor polygon; optionally require a verified assignment and duty slip. Process a test plate and manually accept the ANPR result so its sighting is linked to that vehicle. In **Digital Twin**, check the movement trail and any route findings. Observe the same plate at an unexpected camera or outside the corridor to produce a reviewable route deviation; move a connected reviewed track from inside to outside the corridor to test a boundary crossing. Add a restricted polygon around a known GPS test point and verify an inside sighting creates an unauthorized visit finding. Reverse the approved checkpoint order to test the sequence rule. Confirm or dismiss a finding as a department officer and refresh; inspect **Audit** for the review. Then revise the route and verify an older finding cannot be newly reviewed under its stale key. An unreviewed plate, missing GPS, missing verified assignment or missing duty must not be treated as proven misuse. Use test data only.

## Vehicle verification milestone: 11 October 2026

Module 9.4 rises from **0.5/5 (10%) to 2/5 (40%)**. The historical milestone text reported **65/90 (72.2%)**, but the current scorecard rows total **64/90 (71.1%)**; the discrepancy was arithmetic, not a newly removed feature. New government sightings store a capture-time attribute snapshot. Supported YOLO type labels are compared with available VIMS attributes; officers can record observed make, model and color with notes. Confirmed mismatches enter a separate high-priority verification review queue. The system does not infer plate swapping or change legal compliance from a mismatch. See [9.4](09-04-vehicle-verification.md) for API behavior, manual checks and limits.

**160 backend tests passed against isolated PostgreSQL** and the frontend TypeScript/Vite build passed. A pre-migration backup was saved as `data/just-meter-before-verification-20261011.dump`; migration `0009_vehicle_verification` is active and `alembic check` reports no drift. Backend and database are healthy. A read-only live verification API/proxy smoke check passed. The new table has zero records because the live database contains no VIMS source and no new government sightings were created for this check. Existing counts remain 106 vehicles, 424 frame events, 132 recognitions, 9 tracks, 6 government sightings and 112 evidence records. No external notifications were sent. Browser interaction and model accuracy remain untested.

## Automated supervisory alert milestone: 15 November 2026

Confirmed High/Critical violation risk tasks now create a transactional supervisory alert outbox row. A dedicated Docker worker checks current case status, accepted recognition, archived image integrity and department recipient before attempting email delivery. The dashboard shows delivery state and separate human acknowledgment; the API enforces department access. This closes a cross-cutting requirement in section 7.1 but leaves the module score at **64/90 (71.1%)** because the remaining gaps in modules 9.10, 9.15 and 9.16 still apply. See the [alert workflow](automated-supervisory-alerts.md).

**167 backend tests passed in Docker against isolated PostgreSQL**, including seven new alert tests. The frontend TypeScript/Vite production build passed. A backup was saved as `data/govtrack-pre-alerts.dump` before migration `0010_supervisory_alerts`. The rebuilt backend and database are healthy, `alembic check` reports no schema drift, and the new alert table is empty until a qualifying observation is captured. The worker started with `ALERT_DELIVERY_ENABLED=false`; the frontend proxy returned the expected 401 for an unauthenticated alert request. No external message was sent. Browser interaction and SMTP acceptance against a live provider remain untested.

## Recommended next implementation sequence

### Expanded sprint: complete the supervised case workflow

**Implementation note:** Migration `0013_review_incidents` adds stable incident records, unique sighting links and append-only decision events. The API supports department-scoped incident review and versioned confirm/dismiss actions. This queue is additive to the original challan workflow. Merge/split, incident-evidence association, API/runtime verification and a complete regression pass remain open.

**End-to-end outcome:** A registered observation becomes an evidence-backed incident, receives a versioned policy assessment, is reviewed by an authorized officer, can receive an explanation or dispute, and progresses through independent case approval, tracked delivery and reporting. Source corrections invalidate affected decisions without overwriting original evidence or issued documents. A reviewer should complete the supported workflow through the UI without database edits.

### Committed implementation scope

| Work package | Concrete deliverables | Completion evidence |
|---|---|---|
| 1. Incident grouping and review | Stable incident IDs linking sightings, evidence and separate rule findings; conservative grouping suggestions; department-scoped queue; confirm/dismiss decisions; audited merge/split; optimistic concurrency and retry-safe links | Repeated observations of one event count once; separate events remain distinguishable; uncertain identity/time stays pending; merge/split and stale-review tests pass |
| 2. Policy and case eligibility | Versioned rule/exception configuration, explicit precedence and evaluation reasons; incident-based recurrence; approved-policy activation gate; stale source/policy/grouping invalidation; retire sighting-count automatic drafting from the operational path | New cases reference eligible reviewed incidents and their policy/evidence basis; pending, dismissed, review-only and correction-required records cannot qualify; existing issued PDFs remain unchanged |
| 3. Explanations and disputes | Explanation requests, submission receipt/reference, notes and restricted attachments, reviewer decisions and visible timeline; authenticated staff intake plus a case-scoped expiring invitation for direct submitters; configurable deadlines without invented statutory periods | A submitter can respond to an invited case without gaining fleet access; token expiry/revocation, upload limits, access checks, duplicate submission and correction/appeal paths are tested |
| 4. Ownership and review workspace | Unified incident/case detail linking source checks, evidence, explanations, decisions and delivery; explicit assignment and scoped time-bounded delegation with reasons and history; transfer behavior and independent approval checks | Normal, uncertain, disputed and reassigned cases complete through the UI; delegation expiry and department transfer cannot silently widen access or bypass separation of duties |
| 5. Reliable formal delivery | Extend the transactional outbox to explicitly authorized warnings/case notices; immutable content/document references, idempotency, bounded retry, attempt history, source/approval recheck before dispatch and an ambiguous-send reconciliation action | A source change between queue and dispatch blocks sending; worker restart does not blindly repeat an uncertain send; provider acceptance is distinguished from recipient acknowledgment; tests use a local mail sink |
| 6. Reporting and evidence history | Incident/decision-based dashboard and exports alongside clearly labelled observation counts; queue age, source holds, delivery status and data freshness; scheduled report generation through a worker; append-only evidence review events and recorded correction reasons | Dashboard and exported totals reconcile against fixtures; scheduled jobs are idempotent and scoped; evidence review changes retain their history; report delivery is opt-in and permission checked |
| 7. Ingestion and operational reliability | Live transport event IDs and duplicate suppression, ingestion/upload limits, camera last-seen and queue/failure health, retention dry-run tooling, backup/restore commands and a documented recovery procedure | Duplicate/restarted live requests cannot create duplicate records; bounded workload checks expose latency/backlog; a Docker restore drill verifies records, evidence references and issued PDFs; retention previews identify protected records without deleting them |
| 8. Evaluation and release verification | Reproducible labelled-clip evaluation runner and report format for detection, OCR, tracking and checkpoint counts; basic confidence/quality summaries; browser workflow tests; integrated backend regression and frontend build; maintained setup/API/status docs | Synthetic fixtures validate the evaluation pipeline only; real accuracy is reported only when approved labelled data exists; all release checks run against the final integrated revision and limitations are recorded |

The policy editor stores proposed institutional rules; its existence does not approve them. Preserve the current prototype evaluation as an explicitly labelled demonstration/shadow path where needed for compatibility. Do not supply a replacement legal threshold or fine without an approved policy. Physical device credentials and trustworthy capture clocks remain distinct from account-based camera registration and transport deduplication.

### Implementation order and checkpoints

1. **Baseline and contracts:** Record the current schema and full Docker regression baseline; take a database/evidence backup; define incident identity, decision versions, submitter access and delivery states. Use additive migrations and preserve existing IDs and API compatibility where needed.
2. **Incident-to-case core:** Complete packages 1-2 and the core review workspace. Integrate source correction and evidence history before adding new dispatch paths. Verify the repeated-sighting defect, stale approvals and historical case compatibility at this checkpoint.
3. **Complete staff and submitter workflows:** Add explanations/disputes, scoped delegation and formal outbox delivery. Test the full normal/disputed/corrected case lifecycle with a local mail sink and restricted test identities.
4. **Operational closure:** Finish reporting, scheduling, live retry protection, health visibility and evaluation tooling. Perform a restore drill and bounded workload checks with declared inputs and measured results.
5. **Final integrated acceptance:** Run the complete backend suite, schema checks, frontend build and browser workflows on the same final revision. Fix integration failures, then update module evidence and rescore each requirement group individually. Remove temporary sprint documentation only after its completed outcomes and remaining gaps are captured in this maintained status file.

These checkpoints belong to one expanded milestone. Foundational schema, policy and access decisions precede dependent UI, case and notification changes; increasing scope does not remove those dependencies.

### Definition of done

- A normal reviewed incident, an uncertain observation, a dismissed incident, a disputed case and a later source correction each have a complete tested UI/API path.
- Grouping, review and eligibility use stable incident identity. Repeat frames, overlapping rules and transport retries do not inflate incidents, cases or notifications.
- Pending/dismissed incidents and insufficient-time/source observations cannot become eligible confirmed incidents. A grouping/source/policy change invalidates affected reviews and approval fingerprints before any formal action.
- Every sensitive transition checks actor, department/delegation, current version and evidence basis, and records an attributable reason. Direct submitters can access only their invited case surface; independent approval remains enforced.
- Formal delivery has durable attempts, controlled retries and explicit uncertain outcomes. External sending remains disabled unless separately configured and authorized; no real notices are sent by acceptance tests.
- Historical observations, issued PDFs and case audit history remain intact. Existing evidence edits gain review history without pretending missing historical events can be reconstructed.
- Reporting distinguishes observations, incidents, reviewer decisions and issued cases, and exposes relevant freshness and exclusions.
- Final-revision Docker regression, migration, frontend, browser and restore checks pass. Any test not run, missing dataset or external dependency is named rather than marked complete.
- Documentation contains the actual delivered behavior, final validation results and a requirement-by-requirement score update. No target completion percentage is promised in advance.

### External dependencies and explicitly deferred scope

The sprint aims to finish the bulk of the remaining supervised-workflow software, not all 18 original modules. Institutional VIMS schema/sign-off, approved exception/penalty policy, real camera credentials/clocks, representative labelled footage, operating ownership and pilot acceptance remain external dependencies. Obtain those in parallel; use synthetic/local fixtures where needed and label their limits.

Training/adapting appearance and OCR models, validated automatic cross-camera reidentification, predictive misuse analytics, real payment collection, live institutional connectors without a supplied contract, public infrastructure/TLS deployment without a target environment, and field shadow-operation acceptance are deferred. Evaluation tooling, import contracts and policy controls should make those follow-up tasks easier, but must not be scored as those capabilities being complete.

The earlier audit's field-validation and institutional release phases still apply. A larger software sprint cannot substitute for labelled accuracy measurements, a useful shadow-operation period or institutional acceptance.

## Manual acceptance test

Run the app locally with Docker Desktop. In PowerShell from the project root:

```powershell
docker compose up -d --build
docker compose ps
```

Open the frontend at **http://localhost:15173** (the configured host port), API docs at
**http://localhost:8000/docs**, and check **http://localhost:8000/health**. Use the
existing demo passwords unless they were changed: `admin@justmeter.gov` / `admin123`,
`transport@justmeter.gov` / `transport123`, `supervisor@justmeter.gov` /
`supervisor123`, and `auditor@justmeter.gov` / `auditor123`.

1. **Admin and department setup:** Sign in as admin. Open **User access**, edit the
   transport and supervisor users, assign the same existing department, save, and
   confirm it appears in each account row. Create a temporary officer, verify the
   required department validation, then disable/re-enable it and revoke its sessions.
2. **Fleet and scoping:** Sign in as transport officer. Check Fleet and Spotted counts.
   Return to admin, change the officer to a different department, sign in again and
   confirm the lists and counts change. Try opening a record URL copied from the
   other department; it should be absent or return 404. An unassigned officer should
   see no fleet records.
3. **Evidence and images:** As an assigned officer, open department evidence and
   download a plate crop. The UI/API should not provide full camera frames or raw
   frame events to officers. As admin, verify the full-frame view is available.
4. **Reports:** Generate daily, weekly and monthly reports as admin and assigned
   officer. Compare the selected department totals. Download CSV and PDF and open
   them; verify date range, summary and trend rows. Auditor reports should show the
   platform totals.
5. **Audit:** As admin, change a test user’s department or role, then open **Audit**
   and filter by actor/action/date. Confirm the change appears. Auditor can read the
   history; transport officer receives no audit access.
6. **Session revocation:** Keep the officer logged in in a second browser/private
   window. Revoke that user from admin **User access**. Refresh the officer page; the
   session should expire and require sign-in.
7. **Existing workflows:** As admin, inspect Overview, Authorized Vehicles, VIMS
   preview, Duty, Spotted, Evidence, Risk/Violations, Digital Twin and Challans. Use
   existing records and read-only previews first. For write actions, create a clearly
   identified test record and remove it only through the application workflow. Check
   the related audit/history view after an action.
8. **Camera/ANPR/tracking:** If a camera is available, open **Live Camera**, grant
   browser camera access and register its department, area, location and permitted
   administrator account before ingestion. Scan a consenting test plate and verify the
   recognition/evidence/review chain. Keep a vehicle in view for several frames:
   its box should retain a track suffix and **New tracks** should increase once.
   As admin, save a checkpoint line in the tracking panel and move the vehicle-box
   center across it. Verify **Crossings** increases once for the track; inspect
   `/api/checkpoint-crossings` and `/api/vehicle-tracks`. Upload a short video with
   two vehicles or an occlusion; compare observations, tracks and crossings against
   the footage. Review accepted plate reads from two different live camera IDs and
   confirm a proposed link in the tracking panel. Also submit a test image through
   the mobile scanner. Do not use a real enforcement notice or external notification
   for this acceptance check.
   Verify uploaded footage displays declared/unknown time and remains review-only
   after plate acceptance. Re-upload identical bytes/settings and confirm cached
   replay without additional records; changed camera settings should conflict.
9. **Movement trail:** Open a registry vehicle in **Digital Twin** and inspect the
   new movement section. Existing sightings should appear in time order. A reviewed
   live track with a checkpoint crossing should add a labelled crossing, and an
   administrator-confirmed link should add a separately labelled camera link.
   Use the history date filters and compare against the source observations.
   Sign in as a department officer and check that other departments' vehicles and
   unscoped cross-camera links are absent.
10. **Restart persistence:** Run `docker compose restart backend`, sign in again,
   and confirm test data and review history persist. Check `docker compose ps` for a
   healthy backend and database.
11. **Source-change review:** With isolated test records, import a changed source or
   confirm coverage and inspect **Authorization source changes** on the dashboard.
   Compare original findings, rechecks and later source changes. Verify department
   isolation, required reasons, immutable decisions and stale-review conflicts.
   Pending/correction-required reviews must block formal actions and dispatch;
   previously issued documents must remain accessible. Keep external delivery disabled.

The demo account passwords are for local evaluation. Do not expose this setup publicly
with demo credentials or the local signing secret. Browser camera permissions require
a secure context such as localhost or HTTPS. Model results vary by camera, lighting,
plate style and image quality; a successful workflow check does not establish OCR
accuracy.

## Status definitions

- **Not started:** no meaningful module-specific implementation; incidental inputs do not count as an engine.
- **Partial:** some scoped requirements implemented, with substantial workflow/data/authorization gaps.
- **Substantial implementation:** at least 80% under this rubric, with explicit remaining gaps.
- **Complete against scope:** all scored requirements implemented and intended workflow validated. No module currently meets this definition.


## Observation provenance increment: 19 November 2026

Historical snapshot: the camera enrollment and identical-upload replay gaps described below were subsequently addressed by the next milestone; physical-device trust and incident grouping remain open.

Live/video ingestion shares ANPR and evidence creation, including context frames without a readable plate. Recorded uploads expose separate capture/receipt/processing metadata and declared/unknown time trust. Manual plate acceptance cannot turn an uploaded observation into compliance, risk, or challan history. Existing live processing remains a server-receipt estimate; trusted camera enrollment is still pending. JSON payload additions require no schema migration or historical backfill.

Validation: 173 backend tests passed through Docker against isolated PostgreSQL, plus a focused seven-test checkpoint/video-time rerun after the final live track-response correction. The frontend TypeScript/Vite production build passed in Docker. Tests use synthetic inputs/stubbed inference; approved labelled footage, browser interaction, model accuracy, and institutional clock/policy acceptance remain pending. Repeat uploads can still create separate review records; durable source replay suppression and passage grouping remain future work. See the [observation contract and labelled-clip procedure](09-01-vehicle-detection-engine.md#observation-provenance-increment-19-november-2026).


## Camera registration and video replay milestone: 19 November 2026

Registered camera admission now applies to live/mobile and recorded ingestion. Administrator configuration records department, area, location, coordinates, direction, permitted accounts, active status, revision, and audit history. A durable video ledger suppresses identical uploads, rejects conflicting source settings, and resumes failed/expired processing from atomically saved frames. The frontend includes camera registration and identifies cached replay results without increasing its session totals. Recorded observations remain review-only after plate acceptance.

179 backend tests passed in Docker against isolated PostgreSQL. After a final cached-frame timestamp-order correction, all six camera/replay tests passed again. The frontend TypeScript/Vite build passed. Migration `0011_camera_registry` is applied and `alembic check` reports no pending operations. A pre-migration database backup is stored locally at `data/govtrack-pre-camera-registry-20261119.dump`. Camera registration starts empty; real locations and permitted users must be configured by an administrator.

The API-level upload/evidence/identity-review workflow is covered with synthetic clips and stubbed inference. Browser interaction and accuracy measurements on approved labelled real footage remain pending. Live frame transport deduplication, physical device credentials, trusted clocks, and detection of re-encoded duplicate clips remain future work. See the maintained [camera/replay contract](09-01-vehicle-detection-engine.md#camera-registration-and-replay-control-19-november-2026).


## Source-change review milestone: 22 November 2026

Successful source imports and coverage confirmations append reassessments for linked historical observations. The dashboard exposes original/rechecked decisions, later applicable source changes, and immutable reviewer reasons. Same-department Supervisory Officers and Administrators can retain the original decision or request source correction. Source changes invalidate stale reviews and case approval fingerprints. Pending/correction-required reviews block formal actions and notification delivery; archived observations and issued documents remain intact. Existing approvals without source changes retain their prior fingerprints.

Validation: the full 187-test backend regression suite passed in Docker against isolated PostgreSQL. Sixteen targeted source/alert checks passed after the final dispatch race guard, followed by nine source-review checks after the historical-fingerprint compatibility adjustment. The frontend TypeScript/Vite build passed. Migration `0012_source_reassessment` is applied; `alembic check` reports no pending operations. At the 22 November validation, backend/frontend were healthy, the alert worker was recreated with the new guard, and the source-review UI module was served. The application-schema backup is `data/govtrack-pre-source-reassessment-20261122.dump`.

This increment preserves and explains the existing prototype precedence; it does not establish an approved institutional exception catalogue or automatically rewrite past findings. A real VIMS data contract, policy-owner acceptance, source-correction operating procedure, incident grouping, and browser-driven workflow validation remain pending. See [duty/source-change workflow](09-09-duty-slip-verification.md#source-change-review-increment-22-november-2026).
