# 9.18 AI Model Monitoring — current increment

The **Model quality** screen and `GET /api/model-monitoring` summarize stored inference metadata for a 7, 30, or 90 day window. The endpoint is read only and available to Administrators and Auditors. Camera filtering uses the camera ID stored at capture time.

## Definitions

| Metric | Meaning |
|---|---|
| Analyzed frames | Stored vehicle detector frame events in the selected window |
| Vehicle boxes | Sum of vehicle detections across those frames; repeat frames can count the same physical vehicle again |
| Plate candidates | Stored OCR recognition outputs, regardless of review status |
| Confidence bands and mean | OCR model scores from 0 to 1, grouped into fixed bands; these are not correctness probabilities or accuracy |
| Review outcomes | Current accepted, review required, or rejected state of each candidate |
| Human reviewed | Records with a reviewer identity |
| Human corrected | Accepted human reviews where final plate text differs from the model's normalized text; this is not an accuracy rate |
| Model versions | Recorded detector model/version per frame and OCR model per candidate; version counts do not measure either model's performance |

The query analyzes at most the latest 20,000 rows of each source in the selected period. When either source exceeds that limit, the API and screen mark the counts incomplete. Records without capture timestamps are outside the time window.

**Accuracy remains NOT_MEASURED.** There is no independently labelled, representative ground-truth set connected to this feature. The dashboard does not claim OCR exact-match accuracy, detection precision/recall, drift, calibration, or production validity. Accepted reviews and high confidence cannot substitute for independent labels. Model adaptation and field evaluation remain outstanding.

## Manual check

1. Sign in as Administrator or Auditor, open **Model quality** in the Administration navigation, and change the period and camera filter.
2. Compare the plate candidate and review counts with **ANPR Review**. The model view counts all statuses in its time window; ANPR Review defaults to items needing review.
3. Inspect the confidence bands, model versions, and camera table. A period with no recognitions should show empty counts and a clear no-data state.
4. Confirm that the accuracy notice says **not measured**. A Transport Officer should not see this navigation item or access `GET /api/model-monitoring`.

The 9 December 2026 regression passed 193/193 backend tests in an isolated PostgreSQL schema, including two monitoring tests. The frontend build passed. The live API returned data for an administrator and auditor and denied a transport officer. Browser interaction and labelled-footage evaluation remain for manual validation.
