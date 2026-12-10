# Module 9.1 — Vehicle Detection Engine

> **Original scope target: 9.1 Vehicle Detection Engine.** Scope v2 remains a proposal pending supervisor and FYP committee review. This guide records the current prototype, limits, and implementation status for the original module.

## Status

**Historical estimate:** 80% under the original 18-module rubric. See [current original-scope status](implementation-status.md); this estimate is not a current validation result.

The implementation supports live laptop frames, mobile-camera frames, and sampled recorded-video analysis. It detects supported vehicle classes with YOLO11 and creates persistent frame-level detection events.

## Scope requirements

The scope document requires this module to:

- Ingest live or recorded video.
- Perform frame-level vehicle localization.
- Classify vehicles by type.
- Detect multiple vehicles in a frame.
- Count vehicles at checkpoints.
- Forward detection output to later tracking and ANPR stages.

## Implemented behavior

### Input sources

- Laptop browser camera.
- Mobile browser camera through an HTTPS tunnel.
- Mobile scanner page served by the backend.
- Recorded MP4, AVI, MOV, MKV, and WebM files.
- Direct image/frame upload API.

### Detection

- Ultralytics YOLO11 using `yolo11n.pt`.
- Supported COCO vehicle classes:
  - Car.
  - Motorcycle.
  - Bus.
  - Truck.
- Multiple vehicles per frame.
- Bounding box for every vehicle.
- Vehicle class label.
- Detection confidence.
- Configurable minimum vehicle confidence.

### Frame-level event metadata

Every analyzed frame stores:

- Unique event ID.
- Timestamp.
- Camera/checkpoint ID.
- Camera area.
- Source type: `LIVE_FRAME` or `RECORDED_VIDEO`.
- Source frame number when available.
- Frame width and height.
- Total detected vehicle count.
- Model name and model version.
- Serialized detection labels, confidence values, and bounding boxes.

## Backend components

| File | Responsibility |
|---|---|
| `backend/detectors.py` | Lazy model loading and YOLO vehicle inference |
| `backend/main.py` | Live-frame, web-camera, recorded-video, and history endpoints |
| `backend/storage.py` | Persistent frame-level detection event storage |
| `backend/models.py` | Frame and recorded-video API response schemas |
| `backend/config.py` | Confidence thresholds and event storage path |

## Frontend components

| File | Responsibility |
|---|---|
| `frontend/src/pages/LiveCameraPage.tsx` | Source controls, live feed, overlays, counters, video upload, and mobile pairing |
| `frontend/src/api/client.ts` | Live-frame and recorded-video API contracts |
| `frontend/src/vite-env.d.ts` | Vite environment-variable typing |

## API endpoints

### Analyze a live frame

```http
POST /camera/frame
```

Multipart fields:

| Field | Required | Description |
|---|---|---|
| `file` | Yes | JPEG, PNG, or WebP frame |
| `camera_area` | Yes | Configured operating area |
| `camera_id` | No | Checkpoint/camera identifier |
| `frame_number` | No | Source frame sequence number |
| `latitude` | No | Camera latitude |
| `longitude` | No | Camera longitude |
| `location_accuracy_m` | No | GPS accuracy in metres |

### Analyze a web-camera frame

```http
POST /api/camera/analyze
```

This uses the same processing flow as `/camera/frame` and is called by the dashboard laptop camera.

### Analyze recorded video

```http
POST /api/camera/analyze-video
```

Multipart fields:

| Field | Default | Description |
|---|---:|---|
| `file` | Required | Recorded video |
| `camera_area` | `Mzd. Division` | Simulated checkpoint area |
| `camera_id` | `VIDEO-CAM-001` | Source identifier |
| `sample_every_n_frames` | 15 | Sampling interval |
| `max_analyzed_frames` | 60 | Processing safety limit |

Example response:

```json
{
  "source_type": "RECORDED_VIDEO",
  "camera_id": "CHECKPOINT-01",
  "camera_area": "Mzd. Division",
  "filename": "demo.mp4",
  "frames_read": 300,
  "frames_analyzed": 20,
  "vehicles_detected": 14,
  "events": []
}
```

### Retrieve detection events

```http
GET /api/vehicle-detection-events?limit=100
```

The limit must be between 1 and 1,000.

## Persistence

Frame-level events are stored in PostgreSQL `vehicle_events`. `data/vehicle_detection_events.csv` is a preserved one-time legacy import source. Docker retains database records in the `postgres-data` volume.

## User interface

The Live Camera screen provides one consolidated Camera Source panel:

- Camera/checkpoint identifier field.
- Laptop Camera / Stop Laptop toggle.
- Mobile Camera pairing control.
- Recorded-video upload.
- Visible camera and video errors.
- Session vehicle, plate, and violation counters.
- Vehicle bounding-box and class-label overlays.

The obsolete duplicate Feed Source panel was removed.

## Mobile HTTPS tunnel

The `mobile-tunnel` Docker service forwards the backend scanner through LocalTunnel:

```text
https://just-meter-ajk-fyp-232424.loca.lt/
```

HTTPS is required because mobile browsers restrict camera access on insecure non-localhost origins.

## Tests

Tests are located in:

```text
tests/test_vehicle_detection_module.py
```

Covered behavior:

- Association of a plate bounding box with its containing vehicle.
- Creation of unique frame-level event IDs.
- Persistence of camera metadata.
- Correct per-frame vehicle counts.
- YOLO model metadata.
- Detection JSON round-trip from storage.

Run:

```powershell
docker compose run --rm --no-deps backend python -m backend.test_runner --postgres
```

Current result: **2 tests passed**.

The frontend also passes TypeScript and Vite production compilation:

```powershell
docker compose run --rm --no-deps frontend npm run build
```

## Demonstration procedure

### Live laptop camera

1. Open the dashboard and select Live Camera.
2. Enter `CHECKPOINT-01` as the camera ID.
3. Click Laptop Camera and grant permission.
4. Point the camera at a vehicle image or vehicle.
5. Observe detected vehicle boxes, labels, confidence, and session counts.
6. Click Stop Laptop.
7. Call the event-history endpoint to show the persisted detection event.

### Mobile camera

1. Click Mobile Camera.
2. Open the displayed HTTPS scanner URL on a phone.
3. Select the camera area and start the camera.
4. Point the phone at a vehicle.
5. Observe the synchronized feed on the dashboard.

### Recorded video

1. Set the camera ID to `VIDEO-DEMO-01`.
2. Select Analyze Recorded Video.
3. Upload a supported video.
4. Show analyzed-frame, vehicle-count, and saved-event results.

## Prototype limitations

- The current YOLO11 weights use general COCO vehicle classes and have not yet been fine-tuned on a dedicated AJK government-vehicle dataset.
- Recorded videos are sampled to keep CPU-only demonstrations responsive.
- Frame events use PostgreSQL. Sampled-video results distinguish box observations,
  new per-camera tracks and configured checkpoint crossings. Crossing counts depend
  on the camera line and tracker stability; they have not been validated against
  physical vehicle counts. See [Module 9.2](09-02-vehicle-tracking.md).
- Plate recognition behavior is documented separately under Module 9.3.


## Observation provenance increment (19 November 2026)

Live and recorded input share plate recognition. Under the current selective-retention policy, no-plate frames retain event metadata but do not create new evidence images; reads needing manual identity review do retain evidence. Video uploads are limited to 100 MiB, remain manual/test input, and never create government sightings, compliance violations, risk tasks, or challan drafts through plate acceptance.

The additive fields live in existing JSON payloads; no schema migration or historical backfill is required. `timestamp` and SQL tracking times retain their legacy processing-time meaning for compatibility. They must not be interpreted as verified capture time. New fields are:

| Field | Meaning |
|---|---|
| `captured_at` | Nullable declared recording start plus decoder presentation offset; never inferred from upload time |
| `received_at` | Server receipt/ingestion time |
| `processed_at` | Server processing time |
| `time_trust` | `UNKNOWN`, `DECLARED`, or live `SERVER_RECEIPT_ESTIMATE` |
| `source_trust` | `USER_SUBMITTED`; caller camera IDs are claims |
| `frame_offset_ms` | Decoder presentation timestamp, absent if unavailable or invalid |
| `time_basis` | Describes whether the time is a receipt estimate or declared start plus PTS |
| `source_digest` | SHA-256 of uploaded video bytes, for identifying repeated source material |

`POST /api/camera/analyze-video` accepts optional `recording_start`, for example `2026-11-01T10:00:00+05:00`. Invalid, timezone-free, and future starts are rejected. Missing, invalid, or non-increasing decoder timestamps leave the corresponding frame capture time unknown. Declared times remain unverified even after a human accepts the plate. There is no trusted-device enrollment or capture-time approval endpoint in this increment. Existing live compliance retains its prototype server-time behavior, explicitly labelled as an estimate.

Repeated uploads can create separate review records/tracks but cannot create extra business cases or sanctions. Source hashes allow operators to identify repeats; durable transport idempotency and passage grouping across uploads remain future work. Context images without an identity stay administrator-visible under the existing access controls. Evidence integrity checks do not prove source authenticity.

### Labelled-clip baseline procedure

Use an approved clip with independently counted passages and exact plate labels. Record camera, duration, resolution, lighting, plate size/angle, glare, occlusion, and model versions. Analyze with fixed sampling settings. For each physical passage, record whether detected, whether linked to the correct plate, exact OCR result, unreadable status, and reviewer correction. Report detected/total passages, exact reads/eligible passages, wrong associations/accepted associations, and reviews/observations; report repeated frames separately. Repeat with the same clip at a different processing time and verify unchanged declared capture times and no enforcement records. Include an unreadable-plate clip and confirm the event metadata is retained without a new context image. Record actual results before making accuracy claims.

No approved labelled real footage was supplied for this increment, so operational accuracy, clock trust, and institutional acceptance remain pending.


## Camera registration and replay control (19 November 2026)

This increment supersedes the earlier repeated-upload limitation above. Before any live or recorded ingestion, an administrator must register the camera from **Live Camera > Camera registration**, selecting its department, area, location, coordinates, direction, and permitted administrator emails. Existing camera IDs are not automatically trusted or registered. Both `/camera/frame` and `/api/camera/analyze` enforce the same admission rule. The existing administrator-only raw-camera restriction is retained. Inactive/unregistered cameras and accounts outside the permitted list receive 403; conflicting area claims receive 422. Live location comes from the registration. Registration revisions are saved in observation/evidence provenance and changes are audited. This controls submitting accounts, not physical device authenticity or clock quality.

`GET /api/camera-registry` and `PUT /api/camera-registry/{camera_id}` are administrator-only. Writes require `expected_revision` (0 for creation), and stale edits return 409. Users must be existing active administrators; the department must exist. Registration is required for the mobile scanner's camera ID too.

Migration `0011_camera_registry` adds camera registrations and a persistent video import ledger without changing historical observations. Video bytes are hashed before inference. Identical bytes and identical camera/recording/sampling settings return the saved response with `replayed: true`, without new inference, tracks, recognitions, or evidence. A filename change does not bypass this rule. Conflicting settings/camera revisions return 409 rather than creating another interpretation of the same video. Historical uploads from before this migration have no reliable full-video digest ledger and are not retroactively deduplicated.

A processing lease admits one worker for a clip. Concurrent duplicates return 409. Each sampled frame's detection, recognition, evidence metadata, and cached result commit in one transaction. A failed request can resume saved progress; a crashed process can be retried after its 10-minute lease expires. A replacement lease fences the old worker from further writes. Cached frames are reused on restart; tracking uses a stable upload stream ID. Files written just before a database rollback can remain unreferenced on disk; they are not exposed as extra review records. Re-encoded or edited video bytes are a different source and require future passage-level duplicate detection.

All recorded observations remain review-only, including registered sources, declared recording times, and accepted plate identity. Camera registration grants no new enforcement authority. Source replay controls here cover recorded videos; live transport sequence/boot-ID deduplication remains separate future work.

Manual workflow: register a test camera with your administrator email, use the matching area, upload a short approved clip, inspect review-required crops under Evidence, and accept/correct its plate under ANPR Review. No-plate frames should have event metadata without new evidence images. Confirm the reviewed video decision still says capture time/source requires verification. Upload the same bytes with unchanged settings and verify the page says previously processed, with identical event IDs and no new review records. Disable the camera and verify further uploads are rejected. Use the labelled-clip procedure above for actual tracking/OCR measurements; synthetic regression results do not establish model accuracy.
