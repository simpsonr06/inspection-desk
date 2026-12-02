# API Specification

Baseline endpoint catalogue. Request/response schemas, status codes, pagination conventions, and authentication mechanism must be specified and tested during backend implementation.

## Authentication
- `POST /auth/login`
- `POST /auth/logout`
- `GET /auth/me`

## Components
- `GET /components`

## Inspections
- `POST /inspections` — submit image and create an inspection
- `GET /inspections` — list/search inspection history
- `GET /inspections/{id}` — retrieve inspection metadata and state
- `GET /inspections/{id}/result` — retrieve inference result
- `GET /inspections/{id}/artifacts/{type}` — authorized artifact retrieval
- `POST /inspections/{id}/review` — record a human review decision

## Models
- `GET /models`
- `GET /models/{id}`

## Analytics
- `GET /analytics/overview`
- `GET /analytics/defects`

## Administration
- `GET /admin/audit-events`

## API rules

- Enforce authentication and role authorization on every protected endpoint.
- Validate request bodies, query parameters, identifiers, and uploaded content.
- Use consistent error response structure and appropriate HTTP status codes.
- Paginate collection endpoints; impose maximum page sizes.
- Do not return local filesystem paths or internal stack traces.
- Artifact retrieval must verify access to the parent inspection.
- Review endpoint must append a human decision and must not mutate the stored inference result.
- Document upload limits, supported media types, lifecycle states, and idempotency behavior.
