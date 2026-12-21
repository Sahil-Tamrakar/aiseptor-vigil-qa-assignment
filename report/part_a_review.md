# Part A - Test Case Review

## Verdicts

| Case | Verdict | Spec Section | What's Wrong | Corrected Expected Result |
|---|---|---|---|---|
| TC-01 | OK | 2.3.2, 2.3.3, 2.5.3 |  |  |
| TC-02 | DUPLICATE | 2.5.3 d | It tests the same join/rejoin behavior as TC-01 on another operating system. The spec specifies X-Device-Id matching, not an OS restriction. |  |
| TC-03 | WRONG | 2.2.1 | The grace interval is left-inclusive and right-exclusive, so 10:15:00 IST is exactly the closing endpoint, not allowed. | 403 JOIN_WINDOW_CLOSED |
| TC-04 | WRONG | 2.2.2, 2.2.3 | FULL_DURATION behavior was assumed even though the exam uses FIXED_END. | 201 Created; `clock_started_at`: `2027-01-20T04:42:00Z`; `ends_at`: `2027-01-20T05:30:00Z` |
| TC-05 | WRONG | 2.5.1 | A retried identical join returns 200, not 201, and returns the same attempt_id. | 200 OK; same attempt_id; no duplicate attempt |
| TC-06 | WRONG | 2.3.2, 2.3.3, 2.3.5 | It calculates the window from the heartbeat rather than the 30-second DISCONNECTED mark. At 10:35:10 IST the rejoin is 20 seconds before the 300-second window ends. | 200; `state`: `ACTIVE`; `rejoin_count`: 1; `rejoins_remaining`: 2 |
| TC-07 | WRONG | 2.3.3, 2.3.5 | Version 4.1.3 has a 120-second rejoin window, not 300 seconds; 10:44:00 IST is after it closes. | 409 ATTEMPT_CLOSED; `details.state`: `AUTO_SUBMITTED` |
| TC-08 | WRONG | 2.3.4 | Disconnect/rejoin never pauses or moves `ends_at`; the exam clock continues. | 200; `state`: `ACTIVE`; `ends_at`: `2027-01-20T05:30:00Z` |
| TC-09 | WRONG | 2.5.3 a | The original join token is invalid after the first successful rejoin. The second rejoin must use the rotated token. | 401 REJOIN_TOKEN_INVALID |
| TC-10 | WRONG | 2.5.3, note 2 | Replay of the same token within 10 seconds from the same device is replay-safe and returns the prior 200 response. | 200; same 200 rejoin response; rejoin_count unchanged |
| TC-11 | OK | 2.4, 2.5.3 note 3 |  |  |
| TC-12 | OK | 2.5.3 b |  |  |
| TC-13 | WRONG | 2.5.3 d | A device mismatch does not increment rejoin_count and does not reduce rejoins_remaining. | 403 DEVICE_MISMATCH; state/count unchanged |
| TC-14 | WRONG | 2.3.2, 2.3.3 | A 40-second outage exceeds the 30-second threshold for 4.2.0, so the attempt is DISCONNECTED and a heartbeat only cannot restore it. | 409 RESUME_REQUIRED; call rejoin to become ACTIVE |
| TC-15 | OK | 2.5, note 1 |  |  |
| TC-16 | WRONG | 2.3.5 | Rejoin at 11:00:20 IST occurs after `ends_at` 11:00:00 IST. | 409 ATTEMPT_CLOSED; `details.state`: `AUTO_SUBMITTED` |
| TC-17 | UNCLEAR | 2.3.6 | The spec defines a reconnect overlay and disabled answer inputs, but it does not define "no data is lost" or a general poor-network success metric. | Ask for measurable answer-persistence and retry behavior; sandbox behavior alone is not normative. |
| TC-18 | OK | 2.4, 2.5.3 c |  |  |
| TC-19 | UNCLEAR | 2.3.2, 2.3.3 | The spec does not state whether heartbeat processing exactly at the 30.000-second threshold wins over the disconnect mark or the server disconnect mark wins first. | Obtain a boundary rule and exact server processing order before setting 200 or 409 as the expected result. |
| TC-20 | OK | 2.4, 2.5.3 d |  |  |

## Missing Test Cases

### MISSING-01 - Replay-safe rejoin does not increment or rotate again
- **Preconditions:** Joined as C-1 on laptop-A with 4.2.0. Attempt was disconnected and rejoined successfully once, producing token rjt_02.
- **Steps:** 1) Capture the first successful rejoin response at 10:22:00 IST. 2) Within 10 seconds, send the same rjt_02 token and X-Device-Id laptop-A again. 3) Inspect the attempt.
- **Expected result:** 200; the same attempt_id/state/ends_at/rejoin_token/rejoin_count/rejoins_remaining response; rejoin_count remains 1; the replayed token remains replay-safe only while the window is open.
- **Specification reference:** 2.5.3 and note 2.
- **Importance:** High - replay-safe behavior protects clients from timeouts and prevents duplicate rejoin counting.

### MISSING-02 - Rejoin limit changes attempt to LOCKED
- **Preconditions:** Joined C-1 with 4.2.0 and perform three countable successful rejoins from DISCONNECTED states.
- **Steps:** 1) Network down and wait beyond the disconnect threshold. 2) Rejoin successfully. Repeat until rejoin_count equals 3. 3) Network down again and wait for DISCONNECTED. 4) Attempt rejoin again.
- **Expected result:** 423 ATTEMPT_LOCKED; the attempt becomes LOCKED; no more than three countable rejoins were accepted before locking.
- **Specification reference:** 2.5.3 c.
- **Importance:** High - enforces the rejoin limit and terminal state transition.

### MISSING-03 - Rejoin terminal attempt
- **Preconditions:** Joined C-1 and then submit or terminate the attempt so it reaches SUBMITTED or TERMINATED.
- **Steps:** 1) Submit or invoke a proctor terminate. 2) Call rejoin with a formerly valid rejoin_token and the same X-Device-Id.
- **Expected result:** 409 ATTEMPT_CLOSED; details.state equals the terminal state (`SUBMITTED` or `TERMINATED`).
- **Specification reference:** 2.5.3 e.
- **Importance:** High - verifies that a terminal attempt can never become active again.
