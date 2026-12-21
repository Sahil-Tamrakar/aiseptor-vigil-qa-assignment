# Part C - Bug Reports and Release Decision

## Genuine bugs

No genuine sandbox bugs were found in the six executed tests. Actual sandbox behavior matched the specification for successful rejoin, rejoin-window expiration, replay-safe rejoin behavior, device mismatch, rejoin limit/LOCKED behavior, and terminal rejoin.

## Highest-risk passing test report

**Bug ID:** PASS-01
**Title:** Rejoin limit correctly moves the attempt to LOCKED after the third countable rejoin
**Environment:** Vigil sandbox practice server; candidate C-1; client 4.2.0; device laptop-A; UTC simulated time

**Preconditions**
1. Start with a reset and a new C-1 session.
2. Join MOCK-101 at 2027-01-20T04:25:00Z.
3. Perform three rejoins after network-down intervals exceeding the 30-second disconnect threshold.

**Steps to reproduce**
1. Network down at 04:50:00Z; rejoin at 04:50:31Z; actual 200, rejoin_count 1, rejoins_remaining 2.
2. Network down at 04:51:00Z; rejoin at 04:51:31Z; actual 200, rejoin_count 2, rejoins_remaining 1.
3. Network down at 04:52:00Z; rejoin at 04:52:31Z; actual 200, rejoin_count 3, rejoins_remaining 0.
4. Network down at 04:53:30Z; rejoin at 04:54:01Z.

**Expected result:** 423 ATTEMPT_LOCKED and the attempt becomes LOCKED because rejoin_count already equals max_rejoins. Specification: 2.5.3 c and 2.6.

**Actual result:** 423 with `error.code` `ATTEMPT_LOCKED` and message `Rejoin limit reached; attempt is locked`.

**Severity:** High - failure could permit attempts beyond the configured rejoin limit or leave a candidate outside the LOCKED state.

**Impact:** A limit-state failure could allow repeated access after the candidate should be locked and escalate support/security risk.

**Evidence:** The redacted JSON and markdown evidence contain the reset, join, network-down, count progression, and fourth rejoin requests/responses.

**Raw request:** `POST /v2/attempts/[REDACTED]/rejoin`, `X-Sim-Time: 2027-01-20T04:54:01Z`, `X-Device-Id: laptop-A`, `Authorization: Bearer [REDACTED]`.

**Raw response:**
```json
{"error":{"code":"ATTEMPT_LOCKED","message":"Rejoin limit reached; attempt is locked"}}
```

**Failure definition:** The test would fail if the fourth disconnected rejoin returned 200, did not increment/maintain the limit, or returned another state-changing error instead of 423 ATTEMPT_LOCKED.

## Release decision

Block only if the remaining production surfaces outside this sandbox cannot be validated. Based on six real passing sandbox tests, no genuine spec violation was found. Proceed with controlled release, with continued monitoring of rejoin limits, replay handling, and terminal-state transitions.
