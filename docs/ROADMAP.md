# Roadmap

The roadmap is phase-gated. A phase is not complete until its acceptance evidence is reviewed.

| Phase | Scope | Exit evidence |
|---|---|---|
| 0 | Environment, repository, documentation foundation | Verified tools, private repo, reviewed docs, first commit/push |
| 1 | Dataset acquisition and validation | Dataset provenance/license record, integrity checks, category/split report |
| 2 | ML experimentation | Reproducible baseline and model comparisons with measured metrics |
| 3 | Backend and database | Schema/migrations, authentication, API tests |
| 4 | Inspection processing engine | Queue/worker lifecycle, inference persistence, artifact handling |
| 5 | Operator frontend | Upload, status, result, history, responsive review workflow |
| 6 | Quality operations and traceability | Human review, audit trail, analytics |
| 7 | Testing and security | Functional, integration, security, and performance evidence |
| 8 | Release and documentation | Reproducible local setup, demo data, final technical report |

## Phase 0 constraints

- Docker and WSL2 deferred.
- No application code.
- No ML training.
- No dataset download until Phase 1 authorization.
- Local deployment only.

## Release milestones

- V0.1: ML proof of concept
- V0.2: Backend and persistence
- V0.3: Operator application
- V0.4: Quality operations and traceability
- V1.0: Tested, documented portfolio release

Dates are intentionally not committed here; sequencing depends on verified phase exits and measured hardware constraints.
