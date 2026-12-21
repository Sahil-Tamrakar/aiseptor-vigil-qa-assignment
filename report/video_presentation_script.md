# Video Presentation Script

**Target runtime:** about 2 minutes.
**Use:** rehearsal notes; the assignment asks for a natural presentation, so practice the points rather than reading word-for-word.
**Privacy:** keep the candidate key, Authorization header, session token, and rejoin tokens off screen.

## Script with screen cues

### 0:00-0:20 - Introduce the assignment

**Show:** The final report cover or the assignment title page.

**Say:**

> Hi, I'm Sahil. For this take-home, I reviewed the AI-written test cases for the Vigil exam client's join, disconnect, and rejoin flow. I treated Section 2 of the Vigil v1.4 specification as the source of truth.

### 0:20-0:45 - Summarize the review

**Show:** Part A of the final report, then the highlighted specification rules.

**Say:**

> I reviewed all 20 test cases individually. My review found six cases that were correct, eleven with incorrect expectations, one duplicate, and two unclear cases where the specification does not define a measurable outcome. I also proposed three missing cases around replay-safe rejoin, the rejoin limit, and terminal attempts.

### 0:45-1:10 - Explain the rule being demonstrated

**Show:** Section 2.3.3 and Section 2.5.3(c) in the assignment PDF.

**Say:**

> I'm demonstrating the rejoin-limit test because it protects an attempt after the candidate has used all allowed rejoins. For client version 4.2.0, the disconnect threshold is 30 seconds. The spec allows three countable rejoins; the next rejoin from DISCONNECTED must return 423 ATTEMPT_LOCKED.

### 1:10-1:40 - Show the actual sandbox evidence

**Show:** The relevant redacted entries in `evidence/sandbox_test_results.json`. Point to the three successful rejoins, then the fourth request and response.

**Say:**

> In the actual sandbox run, the first three disconnected rejoins returned 200, with rejoin counts one, two, and three. The attempt was then taken offline at 04:53:30 UTC, and a fourth rejoin was sent at 04:54:01 UTC to `/v2/attempts/[attempt-id]/rejoin`. The actual response was HTTP 423 with error code ATTEMPT_LOCKED, matching the specification.

### 1:40-2:05 - Summarize the rest of the execution

**Show:** The pytest summary with six passes, then the Part C report.

**Say:**

> I also ran successful join and rejoin, rejoin-window expiration, token replay, device mismatch, and terminal-attempt scenarios. All six selected tests passed. I found no confirmed sandbox behavior that contradicted the specification, so Part C documents this high-risk passing test instead of claiming a bug.

### 2:05-2:20 - Close

**Show:** Part C's release decision.

**Say:**

> My recommendation is a controlled release for the behavior tested, with monitoring. These six scenarios are useful evidence, but they are not a complete test of every product surface. Thank you.

## Evidence to keep visible

- Spec sections 2.3.3 and 2.5.3(c).
- Three successful rejoin responses and the fourth 423 response in the redacted JSON.
- The final six-test pytest summary.

Do not show raw credentials or token values. If an ID or token is visible in the JSON editor, redact or scroll past it before recording.
