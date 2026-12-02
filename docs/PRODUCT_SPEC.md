# Product Specification

**Product:** Inspection Desk
**Version:** 1.0 — approved V1 scope
**Status:** Baseline for implementation planning

## 1. Problem and purpose

Inspection Desk is a web application for recording and reviewing visual quality inspections of metal components. It uses an anomaly-detection model to produce a recommendation and visual explanation. A human inspector retains authority over the final disposition.

## 2. V1 boundaries

### Included
- One component category: metal nut
- Image upload and validation
- Asynchronous inspection processing
- Anomaly score and heatmap/overlay artifacts
- PASS / REVIEW / REJECT model recommendation
- Human review decision: PASS / REJECT / NEEDS_REVIEW
- Inspection history and traceability
- User roles: Administrator, Quality Inspector, Quality Manager
- Local deployment and CPU-first inference

### Explicitly excluded
- Other component categories
- PLC, conveyor, robotics, camera-line, or real-time factory integration
- Chatbot or autonomous agent
- Automatic retraining
- Mobile application
- Multi-tenant SaaS
- Commercial deployment claims
- Automatic final rejection without human authority

## 3. User roles

- **Administrator:** manages users, component configuration, model registrations, and threshold policies.
- **Quality Inspector:** submits images, reviews results, and records inspection decisions.
- **Quality Manager:** reviews inspection history and analytics and oversees quality outcomes.

Authorization must be enforced server-side, not merely hidden in the UI.

## 4. Primary workflow

1. User authenticates.
2. User selects the metal-nut component.
3. User uploads an image.
4. API validates the file and stores the original.
5. API creates an inspection record and queues inference.
6. Worker executes the selected model version.
7. System stores score, generated artifacts, model version, and threshold-policy reference.
8. Policy maps the score to a model recommendation.
9. Inspector reviews the evidence and records a human decision.
10. Inspection history preserves both the model output and human decision.

## 5. Decision semantics

Model recommendation and human decision are distinct fields and events.

- Model recommendation: `PASS`, `REVIEW`, or `REJECT`.
- Human decision: `PASS`, `REJECT`, or `NEEDS_REVIEW`.

The model score is an anomaly score, not a calibrated probability of defect. Thresholds are policy values and must be versioned. A later human decision must never overwrite the original inference result.

## 6. Functional requirements

- Authenticate users and enforce role permissions.
- Accept supported image formats with size and dimension limits.
- Store original image immutably for the inspection record.
- Track inspection lifecycle and processing errors.
- Associate every result with a model version and threshold policy.
- Generate and retrieve heatmap/overlay artifacts.
- Record reviewer, decision, timestamp, and optional notes.
- Provide historical search and basic quality analytics.
- Record security- and workflow-relevant audit events.

## 7. Non-functional requirements and proposed targets

These are engineering targets to validate, not achieved measurements.

- CPU-first operation; one inference worker and one concurrent inference initially.
- Input target: JPEG/PNG, maximum upload 10 MB, with explicit image dimension/pixel limits.
- Initial inference target: under 15 seconds per image on the documented development machine.
- Additional inference RAM target: under 2 GB.
- Dashboard/history API target: P95 under 500 ms under the defined local test load.
- Critical backend logic test coverage target: at least 80%.
- Preserve traceability and prevent unauthorized access to images and results.

## 8. Acceptance principles

A feature is not complete merely because its UI works. It must have tests, authorization checks, failure handling, traceability, and documentation appropriate to its risk. Performance targets must be measured and reported with hardware and test conditions.
