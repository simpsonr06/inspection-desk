# Database Schema

This is the approved logical baseline. Physical types, indexes, constraints, and migrations must be finalized during the backend phase.

## Core entities

| Entity | Purpose | Important relationships |
|---|---|---|
| `users` | Authenticated users and role/status | Referenced by inspections, reviews, audit events |
| `components` | Inspectable component definitions | Referenced by inspections |
| `model_versions` | Registered model artifacts and metadata | Referenced by inspections |
| `inspections` | Inspection lifecycle and immutable inference result | References component, model version, policy, creator |
| `inspection_artifacts` | Original image, heatmap, overlay, and related file metadata | References inspection |
| `review_decisions` | Human decision and reviewer notes | References inspection and user |
| `threshold_policies` | Versioned score thresholds and recommendation mapping | Referenced by inspections |
| `audit_events` | Security- and workflow-relevant event history | References actor and relevant resource |

## Key modelling rules

- Store model recommendation separately from human decision.
- Preserve model score, model version, preprocessing/configuration identity, and threshold-policy identity for each completed inspection.
- Threshold policies are versioned; changing a policy must not rewrite historical recommendations.
- Artifact records contain storage key/reference, media type, byte size, checksum, and creation time. Do not store publicly accessible absolute filesystem paths.
- Review decisions record reviewer, decision, timestamp, and optional reason/notes.
- Audit events should capture actor, action, resource type/id, timestamp, and safe structured metadata. Do not log credentials, session secrets, or raw sensitive image data.

## Inspection fields to plan

At minimum: identifier, component, status, creator, creation/update timestamps, source-image artifact reference, model version, threshold policy, anomaly score, model recommendation, inference duration, and failure code/message where applicable.

## Constraints and indexes to evaluate

- Foreign keys for all relationships.
- Unique model version identifier.
- Unique threshold-policy version within its intended scope.
- Index inspection creation time, status, component, and reviewer/history query fields.
- Enforce valid enumerated states and decisions.
- Use transactions for inspection/job creation and result persistence.
- Define retention and deletion behavior before adding destructive operations.

This document is a logical schema baseline, not an executed migration.
