# Architecture and Product Decisions

This file records approved baseline decisions. Changes require a dated decision entry explaining context, alternatives, consequences, and migration impact.

## Approved baseline

1. Product is named **Inspection Desk**.
2. V1 inspects the MVTec AD `metal_nut` category only.
3. Deployment is local.
4. Development and inference are CPU-first.
5. Frontend: Next.js, TypeScript, Tailwind CSS.
6. Backend: FastAPI.
7. Database: PostgreSQL.
8. ML: PyTorch and Anomalib; compare feature-distance baseline, PaDiM, and PatchCore.
9. Architecture: modular monolith with separately packaged ML inference component.
10. Asynchronous processing begins with a database-backed job table and one worker.
11. Files are stored locally; database stores metadata and references.
12. Human inspector retains final decision authority.
13. Model recommendation and human decision are stored separately.
14. Docker and WSL2 are deferred.
15. GitHub repository is private during development.
16. No application code or ML training during Phase 0.

## Deferred decisions

- Exact authentication/session implementation
- PostgreSQL installation and local service configuration
- Detailed database physical types and indexes
- Exact model and threshold selection
- Artifact retention policy
- Packaging and eventual deployment method

## Change control

Do not silently expand V1. Propose scope or architecture changes as explicit decisions and obtain approval before implementation.
