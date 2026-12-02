# Inspection Desk

Industrial visual quality inspection software for metal components.

**V1 scope:** the MVTec AD `metal_nut` category, local deployment, CPU-first inference, and human-reviewed inspection outcomes.

## Project status

Phase 0 — environment and repository foundation. Application implementation and ML training have not started.

## Product principles

- ML recommendations do not replace the human inspector's decision.
- Preserve the original inference result and the human review decision separately.
- Every inspection must be traceable to its input image, model version, threshold policy, artifacts, and review history.
- Report measured performance only; proposed targets are not measured results.
- V1 is a portfolio/research implementation, not a certified industrial safety system.

## Approved technology direction

- Web: Next.js, TypeScript, Tailwind CSS
- API: FastAPI
- Database: PostgreSQL
- ML: PyTorch and Anomalib; evaluate a feature-distance baseline, PaDiM, and PatchCore
- Processing: one database-backed job queue and one worker initially
- Files: local filesystem for source images, heatmaps, overlays, and model artifacts

## Repository map

- `docs/` — product, architecture, API, data, ML, security, roadmap, and engineering documentation
- `infra/` — deployment and environment assets (no container setup in Phase 0)
- `tests/` — test strategy and, in later phases, automated tests

## Documentation index

- [Product specification](docs/PRODUCT_SPEC.md)
- [Architecture](docs/ARCHITECTURE.md)
- [Database schema](docs/DATABASE_SCHEMA.md)
- [API specification](docs/API_SPECIFICATION.md)
- [ML experiment plan](docs/ML_EXPERIMENT_PLAN.md)
- [Security](docs/SECURITY.md)
- [Roadmap](docs/ROADMAP.md)
- [Decisions](docs/DECISIONS.md)
- [Development setup](docs/engineering/DEVELOPMENT_SETUP.md)
- [Testing strategy](docs/engineering/TESTING_STRATEGY.md)

## Dataset notice

The planned MVTec AD dataset is licensed CC BY-NC-SA 4.0. Its non-commercial restriction must be respected. This project must not be represented as commercially deployable using that dataset without separate permission or appropriately licensed data.

## Current status

The repository documentation is being established. No application code, model training, or performance claims are included at this stage.
