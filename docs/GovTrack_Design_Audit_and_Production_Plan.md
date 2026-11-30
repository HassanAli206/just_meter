# GovTrack: design audit and production plan

> **Reference document:** The project continues to target the original 18-module scope. This audit contains engineering findings plus proposed redesign material that may relate to [Scope v2](GovTrack_SGAD_Revised_Scope_v2.md), which is pending supervisor and FYP committee review. Do not treat proposed v2 priorities as the active implementation plan. Treat dated estimates as snapshots, not current verification. This file does not establish S&GAD approval or deployment.

Prepared for Hassan Ali and the project team | 15 November 2026

## 1. Original project target

The active project remains **GovTrack: Government Vehicle Monitoring and Compliance**, as described by the original 18-module scope. The revised administrative scope is retained separately as a proposal for supervisor and FYP committee review; it is not the active implementation target yet.

The documents describe a substantial vehicle monitoring and compliance prototype, but they do not establish a production-ready government service. Key engineering weaknesses include data authority, temporal record quality, case delegation, evidence custody, and reliable operation. Changing FastAPI to another framework would not solve these problems.

The original project uses vehicle detection, recognition, compliance monitoring, risk assessment, evidence and case management. ANPR supports vehicle observation but does not identify the person in possession, establish an offense, or prove continuous movement.

The original audit proposed a bounded camera pilot as an academic evaluation envelope, not a confirmed deployment. Any alternative laboratory parameters in the v2 proposal remain pending committee review. Do not promise province-wide coverage, continuous routes, verified holder identity, or automatic fraud determinations.

## 2. Historical evidence and limits of this review

Reviewed inputs:

- **S1**: `GovTrack_ScopeDocument.pdf`, the active original scope.
- **S2**: [`GovTrack_SGAD_Revised_Scope_v2.md`](GovTrack_SGAD_Revised_Scope_v2.md), a proposed revision pending supervisor and committee review.
- **I**: `implementation-status.md`, reviewed 11 November 2026, including the scorecard, implementation evidence, milestones, limitations and acceptance procedure.
- Public primary sources listed in section 13, used to verify the competitor claim, locate the current transport-policy listing, and check selected engineering/licensing points.

This design audit is not a current test report. Use [implementation status](modules/implementation-status.md) for dated code/test snapshots. No document establishes S&GAD approval, authorized data access, or a production deployment.

Finding labels:

- **D — Documented:** explicitly described in S or I. This establishes a documented design or reported limitation, not independently verified runtime behavior.
- **R — Design risk:** a consequence or missing requirement inferred from the described design.
- **V — Verify:** the documents do not establish whether the control exists. Inspect code or obtain institutional evidence before calling it absent.

Priorities: **P0** blocks trusted operational decisions or any real enforcement; **P1** is required for a dependable supervised pilot; **P2** is an optimization or later capability. P0 does not mean the university demonstration must stop.

The 71.1% figure is an equally weighted scope-coverage estimate. It does not measure readiness, remaining effort, accuracy, or project value. Twelve polished screens cannot compensate for an incorrect observation timestamp or an unidentified decision authority. Do not replace it with another invented readiness percentage.

## 3. Findings register

### A. Product, policy and institutional fit

| ID | Priority / evidence | Finding and realistic consequence | Required change |
|---|---|---|---|
| A01 | P0 · R · S §§3–5, 9.15 | The design moves from a policy exception to a digital challan without establishing the applicable authority, offence, responsible party or remedy. A software approval role does not establish institutional power to fine someone. | Obtain the current approved policy and delegated authority. Use an internal exception case by default; enable formal sanctions only for an approved process. |
| A02 | P0 · R · S §§3, 9.7, 9.9 | After-hours use, a missing slip, or a deviation is treated too broadly as misuse. Emergency duty, authorized special use, repair, temporary assignment and approved exceptions need explicit handling. These are scenarios to validate, not assertions that all are permitted. | Represent policy applicability, exemptions, precedence, effective dates and evidence requirements. Agree each rule with the policy owner. |
| A03 | P0 · D/R · S §§1, 14; I next steps | IT Board support and prototype review are described, but policy approval, camera access, VIMS permission, operational ownership and enforcement authority are distinct dependencies. | Identify a sponsor, transport process owner, VIMS data steward, camera custodian, case authority and operating/support owner. Record which commitments are actually confirmed. |
| A04 | P1 · D · S §2, PDF pp.4–5 | The comparison says the Pakistan Safe City initiative lacks automated challan generation. PSCA's own site documents automated e-challans [W1]. This undermines the novelty argument. | Rewrite the comparison with named products and cited capabilities. Test differentiation around local authorization reconciliation, offline data, review quality and institutional integration. |
| A05 | P1 · R · S §2 | Labels such as “Google Fleet” and “GovFleet (UK Government)” lack sufficient product references; broad cost and applicability claims are unsupported. | Identify exact products and deployments, compare equivalent functions, and obtain actual cost assumptions. Do not assert that established products cannot be adapted. |
| A06 | P0 · V · S §9.5; I VIMS milestone | An offline exchange contract is implemented, but institutional schema acceptance is outstanding and the reported live VIMS tables were empty. A login page or synthetic fixture does not prove duty data is available. | Obtain a sanitized real export, field dictionary, source owner, update cadence and permission. Validate one real connector first; do not build all three proposed integration modes for completeness. |
| A07 | P1 · R · S §§6, 7.2 | Facility checkpoints are a plausible pilot, but the scope promises broad route/misuse intelligence while excluding onboard GPS and wider infrastructure. Coverage cannot support all those claims. | Make monitored locations and blind areas explicit. Restrict claims to observed presence and validated checkpoint events. |
| A08 | P1 · V · S §§3–6 | The documents do not quantify the current workflow's volume, staff time, missed cases, error rate, or willingness to adopt this system. Technical interest is insufficient evidence of product demand. | Observe real transport-office work and evaluate anonymized past cases. Measure reconciliation time and unresolved exceptions before promising savings. |

### B. Observation, identity and movement logic

| ID | Priority / evidence | Finding and realistic consequence | Required change |
|---|---|---|---|
| B01 | P0 · D · I additional findings #2 | Fourth-and-later observations create drafts. Repeated sightings are not necessarily independent confirmed offences. A frequent legitimate user may appear riskier than an infrequent unauthorized user. Existing approval checks reduce final issuance risk but do not fix bad draft eligibility. | Escalate using distinct, reviewed policy incidents within an approved window. Verify the actual draft predicate in code before changing it. |
| B02 | P0 · D · I additional findings #3 | Recorded-video timestamps are processing times. Uploading a daytime clip at night can invalidate hours, duty, ownership and movement checks. | Separate capture, receipt and processing times. Use a trusted recording start plus video presentation timestamps; unknown absolute time must prevent time-based conclusions. |
| B03 | P1 · D · I 9.1/9.2 | Summed per-frame detections count repeated observations, not physical vehicles. Tracker resets and checkpoint revisions can also change counts. | Separate frames, detections, tracks, crossings, sightings, journeys and incidents. Test occlusion, restart and checkpoint revision behavior. |
| B04 | P0 · R · S §§9.2, 9.11 | Two sightings do not prove the path travelled between them. A missing checkpoint could mean a missed read or camera outage. A road passing beside a restricted facility does not prove a visit. | Display observed checkpoints and uncertainty. Treat expected-checkpoint absence as a coverage/operational query unless stronger evidence exists. Never draw an interpolated path as observed travel. |
| B05 | P0 · R/V · I GPS/geofence notes | Browser coordinates describe the submitting device and may be stale or user supplied. A fixed camera location also may not describe every road in its field of view. | Register trusted camera location, lane, direction, field of view and revision. Keep mobile/manual locations as attributed claims. Mark boundary ambiguity for review. |
| B06 | P0 · D/R · S §§7.2, 9.7 | The scope excludes driver identity verification but includes officer-assignment compliance. The registry's assigned officer is not proof of the person using the vehicle. | Label the responsible assignment separately from observed identity. Obtain dispatch/checkout evidence or an officer statement where actual user identity matters. |
| B07 | P0 · R · S §9.9 | Destination and purpose cannot usually be verified from a single location. A vehicle travelling to a hospital is expected to be observed elsewhere en route. | Evaluate time/place consistency with the authorization; leave purpose and contested route interpretation to evidence-backed review. Do not add an LLM to infer intent. |
| B08 | P0 · D/R · S §9.4; I verification milestone | Appearance mismatch is framed in S as plate fraud with automatic high/critical escalation. Lighting, model confusion and outdated registry color can produce mismatch; matching color also does not prove identity. | Preserve I's conservative mismatch-review queue. Never turn a model mismatch alone into a fraud finding. Record competing explanations and independent confirmation. |
| B09 | P1 · D/R · S §§9.2, 10.2 | Frame trackers are presented as solving cross-checkpoint identity. Local track IDs and cross-camera entity matching are different problems [W4]. | Use local tracking for deduplication and crossings. Start cross-camera correlation with reviewed plate identity, temporal plate ownership, plausible time and explicit confidence. Keep appearance re-identification optional. |
| B10 | P0 · V · I ANPR/registry behavior | OCR correction can attach a private or different vehicle to a government record, especially if a nearest registry match is treated as truth. The documents do not establish all collision and plate-reassignment rules. | Preserve raw OCR and alternatives; never silently force a government match. Store plate jurisdiction/series where relevant and time-bounded plate assignments to stable vehicle IDs. |

### C. Authorization, case handling and data meaning

| ID | Priority / evidence | Finding and realistic consequence | Required change |
|---|---|---|---|
| C01 | P0 · D/R · I 9.9 | Missing authorization in an incomplete or stale export is not evidence that none exists. I already includes coverage/freshness checks; this protection must survive the redesign. | Use explicit authorized / exception candidate / insufficient information / not applicable outcomes. Absence becomes meaningful only within a trusted completeness window. |
| C02 | P0 · D/R · I 9.9/9.10 | Retrospective corrections are incomplete. A valid slip entered later or corrected assignment can change a case without changing when the trip happened. | Store both when a fact applies and when the system learned it. Append reassessments linked to affected cases; retain the original decision and notify responsible reviewers. |
| C03 | P0 · V · S §§9.7–9.9 | A vehicle authorization, department restriction, emergency exception and route policy may conflict. Independent modules can return incompatible answers. | Define one policy decision owner with precedence, specific exemptions, applicability and versioned reasons. Geofence and duty components return facts to it. |
| C04 | P0 · R · S §9.6 | The “digital twin” is called authoritative while it aggregates source and derived data. Treating an aggregate profile as authority risks circular rules and loss of provenance. | Keep it as a Vehicle Case File/read model. Authoritative fields come from identified source revisions and approved local records, never from a risk summary. |
| C05 | P1 · R/V · S §§9.7–9.12 | Duty, route, geofence and movement modules may describe one event several ways. I has some overlap suppression, but full incident-level aggregation is unproven. | Aggregate related findings under one incident with separate rule results. Deduplicate notifications and escalation; record the policy for counting distinct incidents. |
| C06 | P0 · V · I 9.15 | Approval and evidence fingerprints are valuable, but policy/source/identity changes and concurrent actions must invalidate stale decisions consistently. | Verify version checks across all actions and route aliases. Issuance must require an unchanged evidence, identity, policy and authorization basis plus a distinct authorized approver. |
| C07 | P0 · D · I 9.15 | Appeals are officer-recorded. An affected person cannot independently attach an explanation through the reported product. The process depends on the reviewing officer recording objections fairly. | Support a verified submission channel or an auditable intake desk with receipt, attachments, response deadline and independent resolution. A public portal is optional; a usable dispute route is not. |
| C08 | P1 · V · S §§9.15–9.17 | Department transfers, borrowed vehicles, absent reviewers and restricted delegations are not fully specified. Historical ownership alone does not decide who may handle a case today. | Keep capture-time ownership and current delegated case access separately. Add assignment, reassignment, expiry and conflict-of-interest handling. |
| C09 | P0 · D/R · I notifications | Dispatch attempts exist, but a durable outbox and acknowledgments do not. Provider acceptance, delivery, human acknowledgment and formal service are different states. | Persist intended notices transactionally, retry safely and track provider status separately. Do not start a formal appeal clock from “send attempted” unless the approved process permits it. |
| C10 | P1 · D/R · I 9.13; S §9.16 | Sightings are used as partial departmental activity. Camera density and availability distort rankings; observations cannot establish utilization, mileage or cost savings. | Publish coverage, observed passages, data completeness and confirmed incident rates with defined denominators. Add utilization only when authoritative trip/dispatch data supports it. |

### D. Reliability, evidence and security

| ID | Priority / evidence | Finding and realistic consequence | Required change |
|---|---|---|---|
| D01 | P0 · D · I evidence findings | Evidence capture sits inside the live plate-recognition loop; no-plate events lack images and recorded analysis discards plate output. The hard cases have weaker evidence. | Use one evidence pipeline for live/video/manual ingestion; preserve relevant vehicle context independently of OCR success, subject to retention policy. |
| D02 | P0 · D · I evidence findings | Image SHA-256 detects byte changes but does not establish origin, timestamp correctness, metadata integrity or protection against replacement of both data and hash. Latest evidence review metadata remains mutable. | Preserve original objects, append review/correction events, restrict overwrite/delete, anchor manifests independently, verify export hashes and record all access. Describe this as tamper-evident with defined trust assumptions. |
| D03 | P0 · V · I camera binding gap | Authenticated users can still submit false camera IDs, repeated clips or untrusted timestamps unless device/source admission is separately controlled. | Register devices; use scoped credentials, source sequence/boot IDs, replay controls and camera ownership. Keep uploads in a clearly identified test/manual lane. |
| D04 | P1 · V · S §13 | Stable connectivity is assumed, but camera reconnects, central downtime, queue overflow and power loss are normal failure conditions to design for. | Add bounded durable local buffering, idempotent retry, queue-age alarms, explicit data-loss counters, health heartbeats and recovery tests. |
| D05 | P1 · V · S architecture; I main.py pointers | API, video inference, PDF generation and dispatch may contend for resources. File references suggest concentration in main.py, but source is needed to assess coupling. | Keep a modular monolith and move long-running inference/dispatch/report jobs into worker processes. Limit jobs and reject overload explicitly. |
| D06 | P1 · D/V · I PostgreSQL/migrations | Migration backups are reported, but routine off-host backup, matching evidence recovery, restore drills and recovery objectives are unproven. | Restore database plus referenced evidence into a clean environment, verify links/hashes and measure recovery time. A backup file alone is not recovery evidence. |
| D07 | P0 · D/V · I 9.17 | Application department filtering is valuable; camera binding and delegation are absent. MFA and hardened deployment remain gaps. PostgreSQL RLS can help but is not a substitute for complete authorization. | Verify all object access, images, exports, WebSockets and background jobs; restrict privileged roles; add MFA for privileged users; validate TLS, secret rotation and production credentials. |
| D08 | P1 · V · S §14 | Retaining all observations indefinitely exposes unrelated road users and conflicts with proportionate collection. Actual schedules and purge/hold behavior are unspecified. | Separate retention classes for unlinked traffic, accepted sightings and case evidence. Add approved holds, deletion audit, backup expiry handling and restricted access to unredacted originals. |
| D09 | P1 · V · I upload/video/report paths | File uploads, decoders, archive imports, spreadsheet exports and arbitrary camera URLs introduce concrete attack surfaces. No exploit has been established. | Validate type/size/pixel and duration limits, isolate decoding, restrict camera destinations, defend spreadsheet exports and limit expensive requests. Test against a selected OWASP ASVS baseline [W5]. |
| D10 | P1 · V · S §§6, 13; I testing notes | A healthy container and successful build do not establish camera health, usable review screens, responsive APIs under load, or accountable operation. | Add latency/backlog/storage/clock alarms, browser workflow tests, support/runbooks and a named incident owner. Define a bounded service target before buying capacity. |

### E. AI, scope structure and delivery

| ID | Priority / evidence | Finding and realistic consequence | Required change |
|---|---|---|---|
| E01 | P0 · D · I AI findings | No representative accuracy evaluation is established. Business-logic tests use fixtures/stubs and cannot validate plate identity. | Evaluate end-to-end passage-to-correct-vehicle performance on real approved footage, including unreadable plates and unknown vehicles. |
| E02 | P1 · D/R · S §10.5 | “300–500 images per vehicle class” supports coarse type classes, not necessarily make, model, color or plate-fraud detection. The proposed labels do not match every promised output. | Define each prediction target and its labels separately. Defer appearance training until it has a validated operational purpose and suitable data. |
| E03 | P1 · R · S §10.5 | Large image counts can hide almost identical adjacent frames. Random image splits would inflate results if the same passage appears in training and test. | Split by passage/session and camera/day; assess familiar fleet and unseen vehicles separately. Hold out difficult conditions and adjudicate labels independently. |
| E04 | P1 · D/R · I 9.18 | Confidence monitoring is partial and confidence is not correctness. Sampling only low-confidence reads misses confident wrong plate identities. | Randomly audit accepted results as well as uncertain ones. Measure false links, missed passages, correction rate and abstentions per camera/condition. |
| E05 | P2 · D/R · I 9.12; S §9.12 | Predictive misuse lacks validated labels, baseline and stable exposure data. Repeat counts are retrospective; more camera coverage can create higher apparent risk. | Defer prediction. Use explainable queue priority and descriptive confirmed-incident summaries first. Later compare any model with simple baselines on time-held-out adjudicated data. |
| E06 | P1 · R · S §§9–10 | Eighteen named modules mix algorithms, policy helpers, views and operational controls. Several share a business decision, but that does not prove duplicate source code. | Consolidate ownership and shared data contracts; retain independently useful security, evidence and monitoring responsibilities. See section 5. |
| E07 | P1 · D · S §7.2 | Production-grade SLA is explicitly excluded in the original scope. The new production goal adds requirements; it is not merely completing the remaining 28.9%. | Agree a revised scope with the supervisor and sponsor; separate academic demonstration, supervised pilot and institutional production acceptance. |
| E08 | P1 · D/R · S p.18 | The Gantt chart postpones integration/database/testing relative to module construction; its module names/order also differ from §9, including a separate audit-log module. Equal groups of six do not imply equal effort. | Integrate vertical workflows weekly, share schema/API contracts early and allocate by dependencies and review capacity. Reconcile module numbering and names. |
| E09 | P1 · V · S stack; I detector | Model, code, OCR and dataset licenses have not been inventoried. Ultralytics publishes AGPL/enterprise licensing options [W6]; deployment assumptions need review. | Inventory exact versions and model/data licenses. Decide acceptable distribution terms with the institution; keep inference behind a replaceable interface. This is not a finding that the current project is noncompliant. |
| E10 | P1 · V · S affordability claims | There is no validated total cost for cameras, installation, compute, storage, power, network, messages, licenses and human review. Review workload may dominate compute. | Build a measured capacity and operating-cost model; obtain local quotes rather than promising low cost from open-source components alone. |

These 48 findings are the complete register for this document-level review, not a claim to have discovered every defect in unseen code.

## 4. Correct operating workflow

1. The institutional registry or approved local process supplies vehicle identities, time-bounded assignments and authorizations. The camera source has a verified identity and configuration.
2. Capture produces an immutable observation envelope with capture/receipt times, source sequence, media reference and trust metadata. Preserve evidence before depending on successful OCR.
3. Recognition produces candidates. Tracking groups frames into passages. A separate identity decision links a passage to a vehicle or leaves it unresolved.
4. The evaluator selects the policy and authorization versions that apply at capture time. It also records which source revisions were actually available at evaluation time.
5. The evaluator returns **authorized**, **exception candidate**, **insufficient information**, or **not applicable**, with reason codes and provenance. “Insufficient information” must never quietly become compliant or guilty.
6. Related findings are attached to one review incident. A reviewer can request an explanation, verify a correction, dismiss the finding, or confirm a policy breach. The record distinguishes a system suggestion from the human decision.
7. An independent authorized approver handles any formal action. A monetary challan is only one possible approved action; internal clarification, warning, reassignment or referral may be the appropriate institutional outcome.
8. A durable notification task records attempts and delivery states. The affected party has an explanation/dispute channel and a receipt.
9. New evidence or source corrections append a reassessment. Issued documents remain historically intact; a withdrawal, replacement or appeal decision is a separate record.

Suggested case states: `OPEN`, `AWAITING_INFORMATION`, `UNDER_REVIEW`, `DISMISSED`, `CONFIRMED`, `PENDING_APPROVAL`, `ACTION_ISSUED`, `DISPUTED`, `RESOLVED`, `WITHDRAWN`. Keep identity-review status, rule outcome, case status and delivery status separate; one overloaded status cannot express all four.

An authorized finding means the available evidence satisfies applicable configured checks. It does not prove that every aspect of the entire journey was lawful. A confirmed internal policy breach is also not automatically a statutory traffic offence.

### Situations the product must handle

| Situation | Correct behavior |
|---|---|
| One vehicle appears in 30 frames and crosses one line | One passage with supporting observations; no repeat-offence escalation. |
| A valid emergency authorization is missing from a stale export | Insufficient information; request authoritative confirmation. |
| A daytime video is uploaded at night | Use trusted capture time; if unavailable, do not evaluate hours or historical assignment. |
| Camera B is offline between observations at A and C | Show the coverage gap; do not conclude the vehicle avoided B. |
| A grey vehicle appears blue under lighting | Attribute discrepancy for review; no automatic plate-fraud assertion. |
| A pool vehicle is borrowed by another department | Use effective dispatch/assignment and delegated case access; preserve original ownership history. |
| An officer revises a duty slip after a case opens | Preserve both revisions and their recording times; reassess affected findings without erasing the earlier basis. |
| Two reviewers submit conflicting decisions | Require expected case version; reject the stale action and display the conflict. |
| A notification times out after provider acceptance | Retry with a stable deduplication key where supported; reconcile uncertain provider status. |
| A plate cannot be read | Preserve limited relevant evidence and unresolved identity; do not invent a registry match. |
| A camera shows a road adjacent to a restricted facility | Evaluate the observed lane/area; do not claim entry into the facility. |
| An officer dismisses their own vehicle's case | Block or require independently authorized handling according to the agreed conflict policy. |

## 5. Reorganize the modules without discarding their work

| Existing scope module | Disposition | New responsibility and reuse |
|---|---|---|
| 9.1 Detection | Keep | Detection adapter in the observation pipeline; preserve boxes/classification and benchmark them. |
| 9.2 Tracking | Narrow | Passage grouping, local track continuity and crossing counts. Cross-camera identity remains a separate evidence relationship. |
| 9.3 ANPR | Keep and repair | Plate-to-vehicle association, OCR candidates, review and live/video consistency. |
| 9.4 Verification | Rename/narrow | Vehicle attribute discrepancy review; preserve snapshots and review queue. Defer fraud claims. |
| 9.5 VIMS | Keep | Registry/authorization integration with one accepted connector, source coverage and revision history. |
| 9.6 Digital twin | Rename | Vehicle Case File, a composed read view rather than a new source of truth. |
| 9.7 Compliance | Centralize | One versioned policy decision service consumes facts from duty and location components. |
| 9.8 Geofencing | Merge ownership | Location policy evaluator; reuse polygons and approved-location configuration. |
| 9.9 Duty verification | Merge ownership | Authorization validity evaluator; retain freshness, coverage and human resolution protections. |
| 9.10 Risk | Narrow | Transparent review priority; recurrence based on approved distinct incident semantics. |
| 9.11 Movement | Narrow/merge | Observed checkpoint timeline and limited, reviewable consistency findings. |
| 9.12 Prediction | Defer | Optional later research after reliable labels, exposure data and a useful baseline exist. |
| 9.13 Dashboard | Keep | Operational and executive views with explicit metric definitions and coverage. |
| 9.14 Evidence | Keep, harden | Shared evidence custody, immutable originals, append-only review versions and export manifests. |
| 9.15 Challan | Generalize | Case, explanation, approval, action and dispute lifecycle; retain existing PDFs and approval controls. |
| 9.16 Reports/audit | Separate responsibilities | Reports share read models; security and decision audit remain an independent cross-cutting control. |
| 9.17 Authentication | Keep, harden | Identity, roles, department/case/device authorization, delegation and privileged access controls. |
| 9.18 Model monitoring | Keep, expand | Model quality plus camera, queue, data freshness and operational health. |

The overlap is mainly in **ownership of decisions and terminology**. Detection and OCR are distinct technical operations; evidence and audit serve different purposes; dashboards and reports are different presentations. They need not become separate deployed services or independent places that recalculate guilt.

If the university requires more than ten modules, use twelve defensible capabilities: (1) camera/device management, (2) observation/ANPR pipeline, (3) registry integration, (4) authorization reconciliation, (5) versioned policy evaluation, (6) passage/movement history, (7) vehicle case file and identity review, (8) evidence custody, (9) case/action/dispute management, (10) notifications, (11) reporting/quality/health, and (12) access governance/audit. Define contracts and acceptance outcomes for each; do not create twelve microservices.

## 6. Architecture and technology decisions

Keep **React/TypeScript, FastAPI/Python, PostgreSQL/Alembic and Docker Compose** unless source inspection identifies a concrete blocker. The status identifies a Vite frontend; moving it to Next.js offers no demonstrated benefit for this internal application. The existing PostgreSQL migration already solves a major persistence need. Do not restart with NestJS, Django, MongoDB, Kafka, Kubernetes or eighteen services simply to appear production-ready.

Use one application with explicit internal boundaries, accompanied by independently supervised workers:

- **Capture adapter:** handles the selected camera stream or vendor ANPR event, source identity, capture time and local buffering. The scope alternates between cameras sending plate events and the central system doing recognition; explicitly choose the first pilot path. Support the second through the same contract later.
- **Inference worker:** performs detection/tracking/OCR and returns versioned observations. It can move to a GPU or edge host without moving case logic.
- **Core API/domain services:** registry, authorizations, policy evaluation, cases, access checks and read models. API endpoints call these services instead of embedding competing decisions in multiple routes.
- **PostgreSQL:** authoritative application transactions, source revisions, relationships, idempotency keys, work queue and notification outbox at pilot scale.
- **Evidence storage:** initially a controlled filesystem adapter if appropriate, then an institution-approved object store behind the same interface when operational requirements justify it. Database rows retain stable evidence IDs rather than scattered filesystem assumptions.
- **Delivery/report worker:** handles retries, PDFs, exports and notification status. A database-backed queue is sufficient to start if it supports leasing, retries and recovery correctly; introduce a dedicated broker only after a measured need.
- **TLS entry point and operations:** restricted service networking, managed secrets, backups, health checks and logs. Separate user, camera and administrative trust zones.

Use bounded resource allocation so a long video cannot starve a case reviewer. WebSocket messages are updates to the interface, not the sole durable record. Store accepted observations before acknowledging durable acceptance; explicitly report whether only metadata or metadata plus evidence has been committed.

### Interfaces that make technology changes local

| Contract | Stable output | What can change behind it |
|---|---|---|
| `ObservationSource` | Source ID, capture time/quality, sequence, media reference | Browser upload, IP camera collector, vendor ANPR feed |
| `RecognitionProvider` | Vehicle/plate boxes, raw candidates, scores, model/config versions | YOLO checkpoint, OCR engine, licensed vendor inference |
| `RegistryProvider` | Source entity IDs, effective intervals, revision, coverage and freshness | Approved CSV export, API or read-only institutional view |
| `PolicyEvaluator` | Outcome, reason codes, policy/source/evidence versions | Rule implementation and approved policy revisions |
| `EvidenceStore` | Stable evidence ID, checksum, immutable object version, retention class | Filesystem or approved object storage |
| `NotificationProvider` | Provider attempt/result ID and transport status | SMTP, approved SMS or official WhatsApp integration |

Adapters protect application contracts, not every behavior: replacing OCR still requires recalibration and field evaluation; replacing storage still requires access, retention and restore validation. An interface is not a way around model licensing obligations.

### Minimum data model refinements

Preserve existing stable vehicle IDs, source IDs, event relationships, issued PDFs and audit history. Extend the schema instead of replacing it:

| Entity | Essential semantics |
|---|---|
| Camera/source and configuration revision | Owner, credentials, fixed location/lane/direction, allowed input mode, clock/health status, configuration validity |
| Observation | Source event key, capture/receive/process times, timestamp trust, original evidence references and source revision |
| Recognition/identity decision | Raw OCR, candidates, normalization, vehicle association, confidence, reviewer, decision revision and model version |
| Passage/crossing | Groups observations from one physical passage, with track/session/checkpoint revision provenance |
| Vehicle plate assignment | Vehicle ID, raw/canonical plate, jurisdiction where needed, effective interval and source |
| Authorization/assignment revision | Vehicle, department, permitted user/role where applicable, time/place conditions, exceptions, approval and effective/recorded times |
| Policy version and evaluation | Applicability, approved rule basis, explicit outcome/reasons, complete dependency versions and evaluation time |
| Incident and case events | Grouped findings, evidence basis, responsible reviewer, independent approval, explanations and decision history |
| Evidence object and review events | Original object/hash, versioned metadata, custody/access history, retention class and hold state |
| Outbox and delivery attempts | Stable action key, intended recipient/channel, retry state, provider status and separate acknowledgment |

A `valid_from` value says when a fact applied. A `recorded_at` value says when the platform learned it. Both are needed to explain why an earlier decision differed from a later corrected one. A capture-time snapshot alone cannot represent information that arrived late.

Use separate deduplication rules for transport retries and business incidents. A unique `(source_id, source_boot_id, source_event_id)` can prevent retransmission duplicates, but it cannot decide whether two sightings belong to the same policy incident. Human merge/split operations on incidents need history.

## 7. Functional acceptance requirements

| Requirement | Observable acceptance condition |
|---|---|
| Trusted input | An unregistered source cannot create an operational camera observation; manual/demo inputs remain visibly labelled. |
| Event time | Processing a historical clip never silently substitutes upload time for capture time in compliance. |
| Identity uncertainty | Unreadable or conflicting plate candidates remain unresolved; raw OCR and review history remain accessible. |
| Correct authorization context | Stale/incomplete source data produces insufficient information; an approved applicable exception suppresses the relevant breach candidate. |
| Reproducible policy decisions | A reviewer can inspect the exact policy, source, identity and evidence versions used for each result. |
| Incident grouping | Replaying the same event produces no extra case; multiple supporting frames do not increase repeat-offence count. |
| Case review | Staff can request and receive explanations, attach evidence, dismiss or confirm findings, and see the reasons and actor. |
| Independent approval | The submitting reviewer cannot approve their own formal action when separation is required; stale-version actions fail safely. |
| Source correction | An amended duty or identity record identifies affected cases and appends reassessment; issued history is preserved. |
| Delivery | A crash between case commit and dispatch does not lose the intended notice; retries do not create new business actions. |
| Appeal | An affected party can obtain a receipt and submit a response through the approved channel; the reviewer cannot silently erase it. |
| Reporting | Every chart defines its population, time basis, exclusions, freshness and whether counts refer to observations, incidents or decisions. |

Do not build a full dispatch/booking system until the VIMS owner confirms that it is needed. When VIMS already owns authorizations, GovTrack should reconcile against it and request corrections. If the department has only paper slips, add a minimal approved capture/approval workflow with provenance and export, not a competing shadow registry.

## 8. Non-functional requirements and release gates

The numbers below are **proposed acceptance targets**, not measured results or mandatory government standards. Confirm hardware, load, budget and institutional expectations before committing to them.

| Area | Proposed measurable target | Verification |
|---|---|---|
| Evaluation envelope | Start with 2–4 configured cameras, 50–150 registered vehicles, about 10 active staff users; document frame rate, resolution and measured peak passage rate. | Benchmark this envelope and a defined two-times peak burst; publish hardware/configuration. |
| Interactive response | p95 ordinary case/list API response below 1 second on the agreed dataset and concurrent load; exports are asynchronous. | Load test mixed review and ingestion traffic. |
| Observation latency | p95 connected live observation-to-review availability below 10 seconds at agreed load. | Measure capture-to-availability and receive-to-availability separately; exclude delayed uploads explicitly. |
| Uncertain time | A declared camera clock-error tolerance, initially 2 seconds for review, with affected time-bound rules suspended or qualified when exceeded. | Inject clock drift and boundary-time events; tune tolerance to the actual policy. |
| Replay safety | No extra business case or repeated formal action in duplicate, restart, timeout and out-of-order replay tests. | Failure injection before/after database commit and external sends. |
| Offline tolerance | Buffer at least 60 minutes of the agreed evidence-event rate on pilot capture nodes. | Disconnect networking, restart, reconnect and reconcile count/hash totals. Size disk first; document overflow behavior. |
| Recovery | Initial target RPO at most 24 hours and RTO at most 4 hours for the supervised pilot, pending owner acceptance. | Restore database and evidence into a clean host. If losing a day is unacceptable, strengthen backup/replication before launch. |
| Availability | Initial monthly supervised-service target 99.5% with an explicitly defined service window and outage calculation. | External probes plus incident records. A single-host Compose setup is not high availability and may fail this target without rapid recovery. |
| Access protection | No known critical/high exploitable issue in the agreed security review; cross-department and object-access tests pass for all surfaces. | Selected ASVS requirements, negative authorization tests, privileged account checks and verified TLS [W5]. |
| Evidence | Every decision-supporting object has a matching manifest, provenance and retrievable original; modifications/corrections are attributable. | Tampering, export and restore checks; privileged access audit. |
| Retention | Owner-approved schedules and holds implemented and tested; no invented statutory duration. | Expire a test cohort, verify holds survive and restricted objects cannot be retrieved through stale links. |
| Model quality | Report passage recall, exact-plate accuracy, false vehicle-link rate and review rate on labelled operational footage, stratified by condition. | Frozen holdout, independent label review, denominators and confidence intervals. |
| Human workload | Queue arrivals remain below staffed review capacity; an initial target is routine review within one business day. | Measure actual arrivals, review times, outstanding age and corrections during shadow operation. |

For automatic identity linking, agree a stringent false-link tolerance with the owner. If a proposed tolerance is 0.1%, zero mistakes on 100 samples cannot justify it. Approximately 3,000 independent accepted links with zero observed errors would only put a rough 95% upper bound around 0.1% using the rule of three; correlated repeat frames are not independent samples. A small pilot may therefore need human identity confirmation throughout. This requirement should not be disguised by reporting high average OCR accuracy.

Hard release blockers: no approved policy owner; no usable authoritative authorization data; no trusted capture time; unresolved critical identity errors; evidence not recoverable; cross-department data leakage; no usable explanation/dispute process; or no named operator for faults. A passed build does not waive any blocker.

## 9. Incremental migration and delivery plan

Plan for approximately **14–18 weeks of focused team work** to reach a credible supervised pilot if the code is maintainable and institutional access is available. This is a planning estimate, not a promise of production certification. Academic availability, hardware procurement and departmental approvals can extend it. Actual institutional production requires a separate signed acceptance decision after operating evidence exists.

| Phase | Indicative time | Work and reusable foundation | Exit condition |
|---|---|---|---|
| 0 — Validate the operating problem | Weeks 1–2 | Meet the transport owner, VIMS steward and camera custodian. Inspect 20–30 anonymized real examples across normal and disputed journeys. Map current policy and response process. Freeze predictive and fraud-model expansion. | Named pilot owner; agreed use cases/non-goals; source availability; written rule catalogue and lawful action path. If these are unavailable, label the result an academic prototype and continue synthetic testing without production claims. |
| 1 — Correct event and evidence semantics | Weeks 3–4 | Reuse detection/ANPR/tracking and evidence code. Add capture-time trust, source identity, unified live/video evidence and passage grouping. Introduce new endpoints/contracts behind compatibility adapters. | Day/night upload, no-plate, duplicate/restart and source-spoof tests pass. Existing historical records still open. |
| 2 — Reconcile authorization and policy | Weeks 5–6 | Reuse VIMS importer, freshness/coverage gates, duty store, geofences and versioned risk foundations. Introduce approved rule precedence, effective/recorded history and distinct incident semantics. | Test cases cover emergency/exception, stale source, plate reassignment, policy conflict, correction and transfer. Every result explains its evidence. |
| 3 — Complete the staff workflow | Weeks 7–8 | Generalize existing challan case engine; retain independent approvals, issued PDFs and audit. Add explanation intake, delegated ownership, dispute receipt and transactional outbox. Consolidate UI around the review case. | A non-developer transport officer completes normal, uncertain and disputed cases without database edits. Delivery failure and concurrent-review tests pass. |
| 4 — Operational hardening and measured AI | Weeks 9–11 | Reuse Docker/PostgreSQL; separate workers where needed. Add TLS, privileged access controls, health/queue monitoring, restore drills, upload protections and labelled-footage evaluation. | Restore and workload tests meet agreed targets; security review passes; measured model limitations determine which inputs require human review. |
| 5 — Shadow operation | Weeks 12–14, extend as needed | Observe one department without formal enforcement. Compare system suggestions against independent officer decisions and historical workflow. Record queue load, false matches, missed events and source gaps. | At least a useful operational observation period, with sufficient independent samples for the chosen claims; documented defect closure and operator sign-off. Calendar duration alone does not satisfy sample requirements. |
| 6 — Controlled release and acceptance | Weeks 15–18 if gates pass | Enable only institutionally approved actions for the bounded pilot. Train staff, rehearse incidents and hand over operations. Keep unsupported predictions and fraud classification disabled. | Written acceptance, named owner/support, tested rollback/recovery, measured benefits and agreed limitations. |

### Preserve existing work during each phase

1. Establish a reproducible baseline commit, sanitized seed dataset and actual regression test run. Inspect migration history before adding schema changes.
2. Use additive migrations: new tables/nullable fields first. Keep existing IDs, source identifiers, historical evidence links and issued documents.
3. Backfill only facts that can be recovered. Historical processing time must not be relabelled as known capture time; unknown provenance remains unknown.
4. Put current and revised evaluation behind explicit versions. Run the new evaluator in shadow mode against the same input and review differences with reasons.
5. Route a single pilot source to the new path. Persist a decision-version marker so the same input cannot silently produce actions from both engines.
6. Keep old API shapes through adapters while UI pages move incrementally. Archive or relabel old “violation” results carefully; do not rewrite history as if the new logic had always existed.
7. Roll back application routing with a feature flag when needed. Do not rely on destructive database downgrade after new evidence/cases have been recorded.
8. Remove old write paths only after reconciliation and acceptance. Model replacement, connector replacement and storage replacement each require contract and operational checks.

Most investment in registry UI, source imports, stable IDs, evidence displays, profile aggregation, RBAC, reports, review queues, approvals and PDFs should remain useful. Event construction, time semantics, case eligibility, evidence history and cross-module ownership may need deeper changes. A reliable code-reuse percentage cannot be calculated from the status document.

### Suggested team ownership

Use the three members already listed in the scope, with responsibilities agreed by the team rather than six modules each:

- **Hassan:** capture/observation contract, camera/device trust, inference integration and operational networking; paired review of deployment/recovery changes.
- **Ayesha:** authorization reconciliation, policy semantics, incident grouping and source-correction scenarios; transport-owner validation.
- **Muhammad Hassaan:** case/review/dispute UX, delivery worker, reporting and access controls; paired review of evidence/audit changes.

All three own an end-to-end weekly demonstration. Every schema/interface change needs another member's review. No one should be the only person able to restore the system or explain an enforcement decision. This is a proposed work split, not an assessment of members' skills.

## 10. Evaluation, capacity and operating economics

### Measure the entire chain

Evaluate vehicle passage detection → correct plate association → exact plate read → correct registry link → correct authorization selection → correct policy outcome → useful human decision. Report stage errors as well as the end-to-end result. Do not multiply component scores and call that measured reliability.

Start by benchmarking the current models. Change the model or camera placement based on observed failure modes. Training four models immediately is not justified. Record plate size, angle, glare, night conditions, occlusion, rain where available and camera configuration. Weather augmentation is useful training variation but does not replace real adverse-condition testing.

Metrics should include:

- Physical passage recall and duplicate crossing rate.
- Exact plate accuracy over all eligible passages, with unreadable/abstained outcomes shown, not dropped.
- False vehicle association among accepted links and government/private-vehicle confusion.
- Performance per camera and condition, with independent sample counts.
- Candidate-case precision after independent adjudication, missed relevant incidents where ground truth exists, and dismissal reasons.
- Review effort, queue age, missing-authorization rate and correction latency.
- Outage duration, lost/unrecoverable events, evidence retrieval failures and recovery time.

Human acceptance is not perfect ground truth. Double-review a sample, resolve disagreements and avoid simply training on previous model-influenced decisions. Do not score staff or departments using unadjusted camera exposure or unconfirmed allegations.

### Illustrative capacity calculations, not measured deployment facts

At 4 Mbit/s per camera, four continuously centralized streams require about 16 Mbit/s before overhead and generate approximately **172.8 GB/day** of raw video (4 × 4 million bits/s × 86,400 / 8). Thirty days would be about **5.18 TB**, before replication. Keeping relevant event bundles instead can be much smaller: 2,000 bundles/day at 0.5 MB each is about **1 GB/day**. These are different evidence policies; the event policy must retain enough context for review and cannot be chosen on cost alone.

Review demand can dominate the project: 2,000 passages/day × 10% needing review × 2 minutes per review = **400 minutes/day**, about 6.7 staff-hours. Measure this early. Do not conceal uncertainty to reduce the queue; improve capture quality, source completeness and review ergonomics instead.

For processing, four cameras sampled at 5 frames/s require at least 20 frames/s of sustained inference input before allowing for OCR, tracking and operational headroom. Sampling must still support the vehicle speed and field of view. Measure the complete pipeline on the actual hardware before specifying CPU/GPU purchases.

Obtain costs for camera suitability/installation, network/VPN, power/UPS, host/GPU, storage/backups, approved message providers, model licenses, annotation, staff review and support. The project should win on demonstrated workflow improvement within its deployment envelope, not an unsupported assertion that AI is cheap.

## 11. What to stop, keep and add first

**Stop expanding now:** predictive misuse scoring; automatic plate-fraud claims; full route reconstruction promises; count-based sanction escalation; full make/model/color training; additional integration modes without an actual source owner; major framework rewrites.

**Keep and protect:** stable vehicle identities; PostgreSQL/Alembic migrations; source ownership and transactional import behavior; freshness/coverage checks; capture-time context where trustworthy; conservative human verification; independent approval and stale-version checks; archived issued PDFs; department filters; audited case actions; existing tests and frontend components.

**Add first:** approved rule catalogue; capture-time/source trust; passage/incident distinction; consistent evidence capture; source correction history; practical explanation intake; notification outbox; actual camera/model evaluation; recovery and staffing measurements.

Payment collection is not explicitly listed as an initial inclusion in S. Do not treat it as a universal missing requirement merely because I mentions it. If the approved institutional action creates a payable fine, payment/referral/reconciliation responsibilities must then be specified. Likewise, absence of onboard GPS, facial recognition, physical gate control or Kubernetes is not a defect in this bounded product.

## 12. Files and evidence needed for a code-level follow-up

The following filenames are taken from I and have not been inspected. A sanitized repository archive at one commit is the most efficient next input. Exclude `.env`, passwords/tokens, private keys, real personal records, raw production evidence, database dumps and large model weights.

If sending a smaller batch, prioritize:

| Priority | Files/evidence | What it resolves |
|---|---|---|
| First | `backend/models.py`, `backend/storage.py`, migrations, `backend/compliance_engine.py`, `backend/risk_engine.py`, `backend/risk_store.py`, `backend/challan_store.py`, `backend/challan_api.py` | Actual observation-to-incident predicates, counting, temporal joins, approval invariants and correction behavior. |
| Second | `backend/main.py`, `backend/detectors.py`, `backend/anpr.py`, `backend/tracking.py`, `backend/tracking_store.py`, evidence handlers | Live/video inconsistencies, capture time, OCR association, idempotency and evidence creation. |
| Third | `backend/vims_schema.py`, `backend/vims_store.py`, `backend/duty_verification.py`, `backend/duty_store.py`, `backend/geofencing.py`, `backend/movement.py`, `backend/vehicle_verification.py` | Source coverage, rule precedence, movement inference, mismatch handling and retroactive correction. |
| Fourth | `backend/access.py`, authentication/session code, `backend/audit.py`, notification adapters, `docker-compose.yml`, dependency lockfiles and relevant tests | Cross-department security, trust boundaries, durability, deployment, licensing and test realism. |
| Fifth | Relevant review/profile/case frontend pages and module guides, especially `09-07-compliance-and-risk.md`, `09-09-duty-slip-verification.md`, `09-15-digital-challan.md` | Staff usability and whether interface language overstates underlying evidence. |
| Institutional | Current approved transport rules and exceptions, blank real duty/dispatch forms, sanitized VIMS schema/export, camera inventory, written support/access terms | Whether the product can operate within a real accountable process. |

No source bundle alone can validate real-world suitability. Conversely, stakeholder enthusiasm alone cannot validate code correctness. Both are necessary before claiming production readiness.

## 13. Primary references and scope corrections

Public sources checked 15 November 2026. These support only the specific statements attributed to them; they do not establish an operational partnership or the legal validity of GovTrack decisions.

- **W1 — Punjab Safe Cities Authority, AI-powered e-challan system:** https://psca.gop.pk/ai-powered-e-challan-system/ . Establishes that automated traffic-violation detection/e-ticket capability already exists, contradicting the broad absence claim in S. It does not establish government fleet authorization functionality.
- **W2 — AJK S&GAD, Policies/Service Rules:** https://www.sngadajk.gok.pk/policies-servicre-rules/ . Lists “Revised Transport Policy, 2026”, dated 09.02.2026, and older policies. The linked scan is https://www.sngadajk.gok.pk/wp-content/uploads/2026/03/tp.pdf . This audit does not determine its operative provisions, amendments or applicability to the proposed pilot; obtain the current consolidated rules from the policy owner.
- **W3 — AJK VIMS login, public indexed result:** https://vims.admin.gok.pk/login . The public result identifies an AJK IT Board login; direct retrieval returned 403. No internal schema, API, access grant, duty data or integration capability was verified. Do not infer them from the application's existence.
- **W4 — Ultralytics multi-object tracking documentation:** https://docs.ultralytics.com/modes/track/ . Describes tracking IDs across video frames; it does not make checkpoint-wide vehicle identity an automatic property of local tracking.
- **W5 — OWASP ASVS and logging guidance:** https://owasp.org/www-project-application-security-verification-standard/ and https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html . Use a selected and versioned security verification baseline rather than claiming compliance from an authentication feature alone.
- **W6 — Ultralytics licensing information:** https://www.ultralytics.com/license . Publisher describes AGPL-3.0 and enterprise options. Review the exact components and proposed distribution with the institution before a proprietary deployment; this audit is not a legal determination.

**Current recommendation for the original scope:** continue the existing implementation through evidence quality, measured recognition performance, reliable case review, and role/access validation. Keep Scope v2 as a separate proposal until the supervisor and FYP committee review it. Label work as an academic prototype; obtain applicable data and policy authorization before any institutional use.
