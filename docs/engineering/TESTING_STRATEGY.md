# Testing Strategy

Testing begins with the first implementation phase. Test depth should match risk.

## Test layers

- **Unit:** validation, domain rules, threshold mapping, state transitions, preprocessing, and scoring adapters.
- **Integration:** API/database transactions, job claiming, artifact persistence/retrieval, and authorization.
- **End-to-end:** authenticate, upload, inspect, view result, submit review, retrieve history.
- **Security:** malicious uploads, path traversal, IDOR, role boundaries, injection, CSRF/session behavior where applicable, and resource exhaustion.
- **Performance:** inference latency/RAM and API P95 under a documented local workload.
- **ML evaluation:** fixed splits, dataset integrity, metrics, threshold leakage controls, and reproducibility.

## Quality gates

- Critical backend logic target: at least 80% automated test coverage.
- No test may depend on an uncontrolled external service.
- Use synthetic fixtures for routine tests; dataset-dependent tests must be explicitly marked and licensed data must be handled appropriately.
- Tests must verify that human review never overwrites model inference output.
- Test failure paths and corrupted/missing artifact behavior.
- Record environment, commands, results, and known limitations.

## Evidence

A passing test suite is evidence only for the tested revision and environment. Do not claim a test, security audit, or performance benchmark passed unless it was actually run and its output retained.
