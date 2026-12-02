# Architecture

**Architecture style:** modular monolith, with the ML inference component packaged as a separately testable module/process.
**Deployment:** local.
**Initial processing:** database-backed job table and one worker; no Redis/Celery in V1 foundation.

## 1. Logical components

- **Next.js web app:** authentication-aware operator interface, upload flow, result review, history, and manager views.
- **FastAPI service:** authentication, authorization, validation, inspection lifecycle, APIs, audit events, and job creation.
- **PostgreSQL:** users, components, model metadata, inspections, artifacts metadata, decisions, policies, and audit records.
- **Inference worker:** claims queued jobs, loads the registered model, runs inference, and persists results.
- **ML package:** preprocessing, model adapters, anomaly scoring, heatmap generation, and evaluation utilities.
- **Local artifact storage:** original images, heatmaps, overlays, and model files; database stores metadata and references.

## 2. Inspection lifecycle

`RECEIVED -> QUEUED -> PROCESSING -> COMPLETED`

Failure path: `QUEUED/PROCESSING -> FAILED`.

The worker must claim jobs safely, record start/end timestamps, handle recoverable failures, and avoid silently duplicating completed work. A retry policy must be bounded and auditable.

## 3. Data flow

1. Browser submits image and component identifier to API.
2. API authenticates and authorizes the user, validates content, calculates a cryptographic hash, and writes the original file using a server-generated storage name.
3. API creates inspection and job records in a database transaction.
4. Worker claims a pending job and loads the referenced model version and threshold policy.
5. ML package performs preprocessing and inference.
6. Worker stores score, recommendation, model/policy references, timings, and artifact metadata.
7. Inspector retrieves result and artifacts, then submits a separate review decision.
8. Audit trail records significant actions.

## 4. Reliability and consistency

- Create inspection and job records transactionally.
- Use explicit job states and timestamps.
- Make worker completion idempotent where practical.
- Keep original image and inference output immutable after completion; corrections should be represented as new events or records.
- Store artifact paths as opaque references, never expose filesystem paths directly.
- Handle missing/corrupt artifacts as explicit errors.

## 5. Resource constraints

Development machine has approximately 7.19 GB physical RAM. Start with one worker, batch size 1, FP32, 256×256 input, and one concurrent inference. Measure actual peak memory and latency before increasing resource use. Docker and WSL2 are deferred.

## 6. Architecture evolution

Do not introduce Redis, Celery, microservices, object storage, multi-tenancy, or distributed deployment without measured need and an approved architecture decision.
