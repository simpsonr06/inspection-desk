# Security Baseline

## Trust boundaries

The browser, uploaded image, API, database, worker, and local artifact store are separate trust boundaries. Treat uploaded files and all client-supplied metadata as untrusted.

## Required controls

- Authentication and server-side role-based authorization.
- Secure session handling; protect against CSRF where cookie-based authentication is used.
- Validate file extension, declared media type, file signature, decodability, dimensions, pixel count, and byte size.
- Restrict accepted formats to JPEG and PNG for initial scope.
- Use server-generated storage names; never use client filenames as filesystem paths.
- Store artifacts outside public web roots and serve them only through authorized API routes.
- Enforce request size limits and safe image decoding.
- Use parameterized database access and least-privilege database credentials.
- Keep secrets out of source control and logs.
- Apply safe error handling; do not expose stack traces or internal paths.
- Log security-relevant actions without recording passwords, tokens, or unnecessary image content.
- Validate authorization for inspection and artifact access to prevent IDOR.
- Pin and audit dependencies; review security updates.
- Back up database metadata and artifacts during later operational testing.

## Threat scenarios to test

- Malicious or malformed image upload
- Oversized/decompression-bomb image
- Path traversal via filename
- Unauthorized inspection or artifact access
- Privilege escalation between roles
- Duplicate or replayed review submission
- SQL injection and unsafe query construction
- Worker job duplication or tampering
- Secret leakage through repository or logs
- Denial of service through excessive uploads or queued jobs

## Security scope note

This is an engineering security baseline, not a formal certification or completed penetration test. Record findings, severity, remediation, and retest evidence.
