# Execution Plan

## Phase 1: Assignment analysis
- Complete all 17-page PDF extraction.
- Analyze Section 2 before test-case review.
- Record one verdict for every TC-01 to TC-20.
- Add at most three missing specification-derived cases.

## Phase 2: API framework
- Implement reusable requests-based client.
- Centralize candidate key, client version, device, and simulated-time headers.
- Convert IST to UTC.
- Redact candidate/session/rejoin secrets in evidence.
- Implement reset, session, join, network-down, rejoin, heartbeat, and proctor operations.

## Phase 3: Sandbox execution
- Stop if VIGIL_CANDIDATE_KEY is missing.
- Otherwise reset before each independent scenario.
- Execute at least six reliable cases.
- Compare actual status and fields with exact spec expectations.
- Record PASS, FAIL, BLOCKED, or UNCLEAR only from real responses.

## Phase 4: Reporting
- Report only genuine sandbox/spec contradictions as bugs.
- If no bug is found, prepare a highest-risk passing-test report.
- Generate release decision from actual evidence.
- Prepare genuine AI-usage record.
- Prepare Part E outline for a live demonstration.

## Phase 5: Deliverables
- Generate DOCX and PDF containing Parts A-D.
- Keep Part E separate.
- Audit secret redaction and output consistency.
- Run pytest and documentation/script sanity checks.
