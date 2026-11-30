# GovTrack — Revised Scope v2

**Government Vehicle Entitlement Allocation and Retrieval Support**
Revised final-year project scope for the proposed S&GAD AJK use case
Version 2 · 24 November 2026 · Academic proposal for validation

This is the repository's canonical Markdown working version of the requirements in `GovTrack_SGAD_Revised_Scope_v2.docx`; consult the supplied DOCX for its original layout and wording. This is a proposed scope revision for supervisor and FYP committee review. The active target remains the original 18-module vehicle-monitoring scope until that review is complete and adoption is agreed. This proposal is not S&GAD approval. Code, this document, and implementation records are distinct: requirements below are not claims that S&GAD has approved them or that the code already implements them.

## Project purpose and status

GovTrack is proposed as a system to help authorized S&GAD staff reconcile government vehicle entitlements, allocation orders, custody records, duty authorizations, and return obligations. Camera observations supply supporting evidence and last-observed information for vehicles of interest. Staff review findings, record explanations, approve authorized administrative actions, and verify physical return.

The project extends the existing React, FastAPI, PostgreSQL, Alembic, and Docker application. The primary change is the business model: vehicle administration and retrieval become the core workflow. Existing registry imports, recognition, evidence review, and case infrastructure are reusable foundations; they do not establish the new workflows as implemented.

S&GAD is the intended stakeholder identified by the project team. Sponsorship, access, operating procedures, role mapping, and scope approval are dependencies still to be secured. No partnership or authorized enforcement deployment is claimed. Public policies are research inputs; operational rules require confirmation by an authorized policy owner.

## Institutional basis and policy boundary

Publicly identified sources include the AJK Civil Establishment Code and Government Vehicles Rules 1977, the Revised Transport Policy 2026 listing, transport and retrieval circulars, vehicle forms, and the public VIMS entry point. These sources establish context only. The older published compilation is not a certified current consolidation; scanned policy content is incomplete or not reliably readable. Exact entitlement limits, penalty schedules, retrieval periods, monetary recovery rates, and delegated powers are not asserted.

Every activated operational rule must retain its source document and clause, jurisdiction, effective interval, affected offices, and approval record. Conflicting, missing, or unreadable source material creates a validation task. A newer publication is not assumed to repeal every earlier provision. No adverse finding follows from an unverified rule.

## Problem, objectives, and pilot boundary

The problem to validate is the difficulty of reconciling who is entitled to a government vehicle, which vehicle was allocated, who physically holds it, what use authorization applies, and whether a return instruction has been fulfilled. Current workflow volume, delays, VIMS coverage, and staff impact have not yet been established and must be measured with stakeholders.

Objectives:

- Maintain source-linked vehicle and assignment history without duplicating authoritative VIMS functions unnecessarily.
- Evaluate configured entitlement, allocation, and return conditions at their effective times, including exceptions and unresolved source conflicts.
- Produce observations with capture-time provenance, plate candidates, evidence, and identity confidence.
- Support recall, retrieval, explanation, decision, and return-verification workflows with accountable roles.
- Measure identification errors, reconciliation correctness, correction handling, staff effort, and operational reliability against documented baselines.

The first release targets one participating administrative unit and a small approved camera set. Laboratory sizing uses two streams, a 100-vehicle test register, and five concurrent staff users. These are proposed test parameters, not a confirmed deployment. An authorized export is a suitable first VIMS integration; a live API depends on availability and permission.

The required FYP excludes province-wide coverage, continuous GPS routes, facial identification, autonomous seizure or gate control, automatic criminality/fraud declarations, predictive offender profiling, new foundation-model training, full procurement/maintenance/fuel/payroll systems, and payment collection. Existing route or appearance screens may remain optional review aids. Fines or monetary recovery are enabled only when the competent authority supplies the applicable rule, calculation, and approved process; otherwise record correspondence and referral decisions. A camera sighting cannot establish who possessed a vehicle.

## Proposed roles and authority

Application roles must be mapped by S&GAD to actual designations, jurisdictions, and delegations. Technical administration is not authority to determine liability or sign an administrative order.

| Proposed role | Main responsibility | Boundary |
|---|---|---|
| Platform administrator | Accounts, device credentials, configuration deployment, service operations | Cannot approve own business cases or edit issued decision history |
| S&GAD transport case officer | Review allocations; initiate clarification/retrieval; maintain assigned cases | Acts within delegated scope and recommends rather than assuming sanction authority |
| Competent approving authority | Approve configured allocation, recall, or case actions within delegation | Action-specific, time-bounded authority; independent approval where required |
| Department focal officer | Submit/certify vehicle, custody, duty, and return information | Restricted to their department; cannot unilaterally resolve contested evidence |
| Authorized verification/retrieval officer | Record contact, inspection, physical return, and receipt evidence | Records physical facts; no police or seizure power is implied |
| Affected allottee/representative | Respond to an assigned case and submit explanation/evidence | Case-scoped access; staff-assisted intake must issue a receipt |
| Auditor/oversight reader | Read authorized records, decisions, exports, and access history | Read-only; sensitive records may need separate authorization |
| Registry steward | Resolve source conflicts and publish accepted imports/corrections | Cannot silently overwrite source revisions or grant legal entitlement |

Preserve the department responsible at event time separately from the office currently handling a case. Cross-department oversight must be explicitly delegated. Transfers, loans, recusal, and temporary delegation need recorded effective periods. Recommendation, approval, dispatch, and physical receipt are separate actions. Conflict-of-interest cases are routed to another authorized reviewer.

## Functional modules and acceptance conditions

| ID | Module | Required behavior | Core acceptance condition |
|---|---|---|---|
| M01 | Registry and VIMS reconciliation | Import authorized vehicle, office, person, and allocation data with stable source IDs, validation, preview, rollback, and conflict reporting. Preserve historical plate identity and clearly label local records. Do not assume VIMS contains duty or entitlement fields before schema confirmation. | Identical imports do not duplicate; invalid batches do not partially apply; source and freshness of important fields are visible. |
| M02 | Policy and entitlement administration | Store approved rule versions, effective dates, applicable office/category, vehicle criteria, supplied multiplicity limits, exceptions, and source clauses. Evaluate entitlement separately from allocation. Proposed rules require reviewer approval before activation. | Same inputs and policy version give the same explained result; missing criteria or policy conflicts return review-required. |
| M03 | Allocation, transfer, and custody | Record proposed/approved allocations, order references, effective intervals, handover, reported holder, departmental loans, and verified custody changes. Allocation and possession are separate states. | Cancelling an allocation cannot imply physical return; conflicting active records create a discrepancy rather than silent replacement. |
| M04 | Duty and movement-record reconciliation | Import/attach duty or requisition records and authorized-use exceptions; allow an approved minimal-entry process only where VIMS lacks the data. Compare records with observations and retain clarification. Detailed fleet accounting is out of scope. | An incomplete export does not prove permission is absent; an applicable exception prevents unsupported breach findings. |
| M05 | Vehicle observation and identification | Combine ingestion, detection, local tracking, plate localization, OCR, quality selection, temporal aggregation, and identity review. Produce one passage with supporting images, raw candidates, source/capture times, and model versions. Appearance comparison is optional internal review. | A passage is not counted per frame; uncertain identity remains unresolved; live/video evidence and time semantics are consistent. |
| M06 | Recall and retrieval management | Record approved recall/return instructions, recipients, case-specific deadlines, acknowledgment, follow-up, stays/extensions, inspection, and physical receipt. Link reviewed last-observed evidence to an active authorized retrieval case. | A sighting never marks a vehicle recovered; closure requires authorized receipt or an approved documented alternative. Expired/suspended cases leave the active retrieval list. |
| M07 | Temporal compliance reconciliation | Combine policy, allocation, custody, return instructions, duty data, and trusted observations at the relevant time. Return explained candidate or insufficient-information outcomes and identify cases affected by source changes. | Late corrections append assessments and flag affected cases without overwriting prior basis or counting repeated frames as incidents. |
| M08 | Administrative cases and decisions | Manage clarification requests, responses, recommendations, independent approval, orders/referrals, review, and objections under the confirmed procedure. Reuse case/PDF infrastructure with institutionally accurate document types. | Responses and authority are retained; stale versions and unsupported sanctions are blocked. |
| M09 | Evidence custody and decision audit | Preserve original media, documents, manifests, versioned metadata, and access history. Export reproducible case bundles; implement approved retention and legal/administrative holds. | Altered bytes fail verification; corrections append history; restored bundles preserve links and checksums. |
| M10 | Notices, deadlines, and follow-up | Commit durable notification jobs transactionally with intended actions. Track transport attempts, delivery, acknowledgment, and procedural service separately. Schedule approved-date reminders and suspend actions when required. | Crashes cannot silently lose committed notices; retries do not duplicate actions; provider acceptance is not treated as acknowledgment. |
| M11 | Oversight reporting and quality monitoring | Show unresolved holdings, pending returns, aging cases, verified receipts, source completeness, and review queues. Monitor labelled recognition errors and camera/clock/queue/storage health. Provide scoped exports. | Every metric defines its population and time basis; sightings are not labelled recovered or complete utilization. |
| M12 | Access and operational security | Provide authentication, role/object checks, scoped device credentials, session revocation, privileged-account controls, protected evidence downloads, and auditable delegation. Retain the existing maintainable stack. | Negative tests cover cross-department/case/device access across APIs, images, exports, and live updates; privileged changes are attributable. |

These modules are boundaries within one application. Reuse shared validation, persistence, and audit helpers. A module is justified by its inputs, decisions, and acceptance conditions, not by a separate screen or service.

## Case categories and workflow

Proposed administrative finding categories include entitlement discrepancy; allocation discrepancy; excess/conflicting allocation; overdue return obligation; observed vehicle on an active retrieval list; use inconsistent with permission; identity/registry discrepancy; and record-completeness discrepancy. Each requires an applicable confirmed rule/order before it supports an adverse decision. Use “subject,” “holder,” “allottee,” and “case under review”; reserve “confirmed breach” for an authorized recorded decision.

An import, deadline, referral, or observation starts reconciliation. The engine returns consistent, candidate discrepancy, insufficient-information, or not-applicable. A candidate is assigned; staff obtain explanations and evidence before recommending action. The competent authority records the decision, notices/follow-up are tracked, and an authorized verification officer records physical receipt before retrieval closure.

Keep states distinct:

- Allocation: proposed, approved, active, ended, cancelled.
- Custody: recorded holder, transfer pending, return pending, physically received.
- Case: open, awaiting information, under review, decision pending, action issued, disputed, suspended, closed, withdrawn.
- Delivery: queued, attempted, delivered, acknowledged, or procedurally served as defined by the approved process.

A source correction triggers reassessment; it never silently edits a signed decision.

## Architecture, data, and time

Retain React/TypeScript, FastAPI/Python, PostgreSQL/Alembic, and Docker Compose. Use one application with domain services and a small number of supervised workers. Separate video inference and notification/report work from interactive case APIs. Add a broker or orchestration platform only for a measured need.

Required administrative entities include vehicle; time-bounded plate identity; organization; person; office/posting history; policy version/clause; entitlement decision; allocation order; custody/handover event; duty/use permission; recall instruction; due-date revision; retrieval case; response; decision; receipt; and delegation. Source-owned fields carry provenance. A person's current title cannot rewrite past decisions.

Required observation/evidence entities include camera/source revision; raw observation; local track and passage; OCR candidate; identity decision; evidence object and manifest; reconciliation result and dependency link; review action; outbox item/provider attempt; and access audit. Local track IDs are not vehicle IDs. Cross-camera identity remains an explicit reviewed relationship.

Store when a fact applied and when it became known. A late-recorded fact can apply earlier; prior decisions remain reproducible using what was known then. Store capture, receipt, and processing times separately; unknown capture time blocks dependent time-based conclusions. Use unique transport keys for retry safety and separate business logic for incident grouping. Persist expected record versions. Commit a case change and notice intent in one transaction. Specify whether originals are durably stored before acknowledging evidence receipt.

## Academic contribution and experiments

**Contribution A:** a deterministic temporal entitlement/retrieval evaluator joining policy, office, allocation, custody, permission, and return records. It reports rule, facts, missing facts, exception handling, uncertainty, and affected cases. A dependency index identifies reassessments after corrections.

**Contribution B:** measured multi-frame identification with abstention. Collect bounded, nonduplicate plate candidates per local passage; rank crops with measurable quality; aggregate evidence and retain conflicts; accept only under validated criteria, otherwise request review. A registry match is a consistency check, never a reason to force an uncertain identity. Scores are not probabilities. Select thresholds on development data and report accepted-link error and abstention on held-out passages. Preserve originals; enhanced display images never replace them.

Do not claim invention of ANPR, temporal voting, bitemporal storage, or rule engines. Fine-tuning is optional: first measure the current detector/OCR; if permissioned local data and resources exist, adapt one component selected by observed failure mode and compare under the same protocol.

The proposed data plan aims for 300–500 independent permissioned passages across sessions, including private/unregistered vehicles and unreadable plates. This is a feasibility target, not certification of rare-error safety. Split by passage, vehicle, and session as appropriate; adjacent frames never cross training/test partitions. Report known-fleet and unseen-vehicle results. Public foreign plates do not establish AJK accuracy.

Prepare at least 60 explicit administrative scenarios (normal allocation, office change, transfer, exceptions, late entry, recall, dispute, extension, physical return, source conflict, stale data), each with expected result and rationale before execution. Until validated by an S&GAD reviewer, they are synthetic conformance cases, not institutional ground truth. Compare baseline current-record binary rules (P0), effective-time rules (P1), and effective/recorded-time rules with coverage, exceptions, and correction propagation (P2). For vision compare fixed-policy single-frame, best-quality frame, unweighted passage vote, and quality-aware aggregation with abstention. Report paired passage-level metrics, uncertainty intervals, error categories, negative results, latency and resource use. Maintain permission/license/session/label/split manifests.

## Functional and operational acceptance

Targets below are proposed for the laboratory envelope, revisable with the supervisor/stakeholder; they do not certify province-wide production.

| Area | Proposed acceptance |
|---|---|
| Evaluation envelope | Two streams, 100-vehicle test register, five concurrent staff users; declare hardware, frame rate, resolution, and passage load. |
| Response | p95 routine API below 1 second; live review availability below 10 seconds on declared hardware. |
| Time and provenance | Historical uploads never use processing time as capture time; unknown time/source is visible and blocks dependent conclusions. |
| Case correctness | Approved conformance cases pass; uncertain identity/incomplete source never silently becomes confirmed breach. |
| Retry and concurrency | Duplicate/reordered events and concurrent actions do not duplicate decisions or notice intent. |
| Return verification | Every retrieval closure has authorized receipt or approved documented basis; sighting alone cannot close. |
| Access | Negative checks cover API objects, images, exports, live updates, device credentials, and explicit delegation. |
| Evidence | Originals remain retrievable and hash-verifiable; corrections preserve history; holds/expiry tested. |
| Offline behavior | Declare supported outage; start by testing a 60-minute event buffer; expose overflow and capture loss. |
| Recovery | Restore database plus evidence; proposed pilot RPO ≤24 hours and RTO ≤4 hours, subject to owner acceptance. |
| Privacy and operations | Approved feeds, least privilege, approved retention/holds, sensitive-search/export logs, TLS, no demo credentials, managed secrets, privileged MFA, upload limits, bounded jobs, operator runbooks. |
| Recognition | Report error, coverage, latency, denominators, and uncertainty. Small samples do not justify autonomous adverse action. |
| Human operation | Staff can resolve uncertainty and corrections without SQL; a named operator monitors queue age and failed notices. |

Retention durations and appeal/service deadlines must come from the authorized process, not invented software defaults. A database administrator is not an independent evidence-integrity control.

## Reuse and migration from the current implementation

This mapping responds to the earlier 18-module implementation and is not proof the new function exists.

| Earlier module | Revised location | Safe treatment |
|---|---|---|
| 9.1 detection; 9.2 tracking; 9.3 ANPR | M05 | Reuse ingestion, local tracks, OCR, review; correct passage semantics and measure aggregation. |
| 9.4 verification | M05, M08 | Keep optional assisted discrepancy review; defer automatic fraud classification. |
| 9.5 VIMS | M01 | Reuse imports, preview, ownership, conflict checks; validate contract with source owner. |
| 9.6 digital twin | M01 and case views | Reuse as a vehicle dossier/read model; do not treat aggregate/risk state as authoritative. |
| 9.7 compliance; 9.8 geofencing; 9.9 duty | M02, M04, M07 | Replace generic assumptions with approved administrative policy and source coverage. |
| 9.10 risk; 9.12 prediction | M07, M08; prediction deferred | Use explained review priority; remove count-based punishment and offender profiling. |
| 9.11 movement | M05, M06 | Reuse observed trail and reviewed retrieval-case matches; do not infer continuous route. |
| 9.13 dashboard | M11 | Replace traffic/violation metrics with holdings, returns, case outcomes, data completeness, and quality. |
| 9.14 evidence | M09 | Harden original media, manifests, review history, retention and access logging. |
| 9.15 challan | M08 | Reuse case transitions, approvals and PDFs for approved administrative documents; disable unsupported fine rules. |
| 9.16 reports/audit | M09, M11 | Reuse outputs; revise metric definitions, evidence access audit, and scopes. |
| 9.17 authentication | M12 | Extend roles, action delegation and device identity. |
| 9.18 model monitoring | M11 | Add labelled-error evaluation and operational health. |

Safe migration sequence:

1. Record a reproducible code/database baseline, sanitised seed data, migration head, and regression results.
2. Add schema changes only through additive Alembic migrations; preserve IDs, links, issued artifacts, and audit history.
3. Backfill only recoverable facts; preserve unknown historical capture time and mark untrusted provenance explicitly.
4. Introduce new domain services/contracts behind current APIs. Shadow-evaluate new reconciliation and preserve evaluator versions.
5. Route one authorized test source at a time; use idempotent keys and explicit routing/version markers to prevent dual actions.
6. Keep existing API shapes through adapters during UI migration. Do not rewrite old findings as if new semantics had always applied.
7. Roll back application routing without destructive database downgrade after new records exist.
8. Remove old write paths only after data reconciliation and acceptance. Do not migrate fine formulas into new administrative decisions.

## Delivery, risks, and dependencies

Proposed work split (subject to team confirmation): Hassan—observation integration and deployment reliability; Ayesha—policy, temporal reconciliation, scenario evaluation; Muhammad Hassaan—case/response/receipt workflows, UI, reporting. All members review shared schema, write tests for their work, and demonstrate a complete flow weekly.

Indicative 16-week plan: discovery/scope validation (2 weeks); data and policy foundation (3); observation experiments (3); retrieval/case workflow (3); evaluation/hardening (3); pilot or academic handover (2). This is a plan, not a delivery commitment. No access means an honestly labelled laboratory prototype. VIMS is an existing system to integrate with, not duplicate. Insufficient local imagery means public-data limits and manual identification. Policy conflict leaves a rule inactive. Excess workload requires measurement. Unverified recovery blocks operational release.

Confirm with S&GAD: consolidated policy/amendments; entitlement categories/exceptions; competent authorities/delegations; allocation, recall, handover and receipt forms; return deadlines/extensions; action/objection procedures; VIMS field dictionary/ownership; camera access; retention/disclosure rules; and a reviewer for scenario validation. Do not add booking, fines, or payment features before these are confirmed.

Academic deliverables include revised requirements/design, versioned app/migrations, dataset/split manifest, experiment runner and executed baselines, tests and recovery evidence, operator/user guides, demonstration, and dissertation. A pretrained model is an acknowledged dependency; results must be measured and limitations reported.

## References and evidence status

Sources accessed 24 November 2026. References support only the stated context; no private S&GAD material or authenticated VIMS content was accessed.

| Ref | Source and evidence limit |
|---|---|
| R1 | [AJK Civil Establishment Code, Government Vehicles Rules 1977](https://www.sngadajk.gok.pk/wp-content/uploads/2021/01/CEC-Final.pdf), PDF pp.339–348; current consolidation needs confirmation. |
| R2 | [S&GAD policies index](https://www.sngadajk.gok.pk/policies-servicre-rules/), listing Revised Transport Policy 2026 on 9 February 2026; obtain an authoritative readable copy. |
| R2a | [Linked 2026 policy scan](https://www.sngadajk.gok.pk/wp-content/uploads/2026/03/tp.pdf); entitlement details and amendments need confirmation. |
| R3 | [S&GAD general circulars](https://www.sngadajk.gok.pk/general-circulars/); relevant titles/dates indexed, full scans not reliably transcribed. |
| R4 | [Retrieval circular, Reminder V](https://www.sngadajk.gok.pk/wp-content/uploads/2024/10/Government-Vehicle-Details.pdf); no deadline, penalty, or delegated power inferred from title. |
| R5 | [VIMS data-entry circular](https://www.sngadajk.gok.pk/wp-content/uploads/2024/11/VIMS.pdf); internal schema and access rights unverified. |
| R6 | [Vehicle details proforma](https://www.sngadajk.gok.pk/wp-content/uploads/2024/02/Proforma-Vehicle-Details-18Feb2024.pdf). |
| R7 | [Transport Policy Revised 2022](https://www.sngadajk.gok.pk/wp-content/uploads/2022/10/New-Doc-10-03-2022-15.57.pdf), historical comparator. |
| R8 | [AJK VIMS public entry point](https://vims.admin.gok.pk/login), public indexed login identity only. |
| R9 | Laroca et al., [Leveraging Model Fusion for Improved License Plate Recognition](https://raysonlaroca.github.io/papers/laroca2023leveraging.pdf), CIARP 2023 author version. Prior work; results do not transfer automatically to AJK. |
| R10 | Asil and Yoncaci, [Geometry-Constrained Multi-Frame Character Association](https://pmc.ncbi.nlm.nih.gov/articles/PMC13611203/), Sensors 26(18), 5704 (2026). Multi-frame association prior work. |

Project inputs: supplied `GovTrack_SGAD_Revised_Scope_v2.docx`; earlier 26-page `GovTrack_ScopeDocument.pdf`; earlier `implementation-status.md`; stakeholder/evaluation clarifications recorded 24 November 2026.
