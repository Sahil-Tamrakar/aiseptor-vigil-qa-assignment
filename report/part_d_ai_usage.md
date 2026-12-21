# Part D - AI Usage

## 1. Exact prompt used

The assignment prompt included:

> Review all 20 test cases individually. Assign one verdict: OK, WRONG, WEAK, DUPLICATE, UNCLEAR. Use the specification to justify every verdict.

## 2. Relevant AI response

For TC-10, the AI response was:

> WRONG. Replay of the same token within 10 seconds from the same device is replay-safe and returns the prior 200 response. 401 REJOIN_TOKEN_INVALID is not correct.

## 3. How it was checked

The response was checked against Section 2.5.3, note 2, which defines the replay-safe window. It was also checked by a sandbox rejoin followed by a second rejoin with the same token within five seconds.

## 4. Specification/sandbox evidence

- Specification: 2.5.3 and note 2.
- Sandbox evidence: both rejoin requests returned 200 and the replay did not change the rejoin count in the executed ACTIVE/resume setup.

## 5. Accepted, modified, or rejected

Modified and accepted. The verdict was accepted as WRONG, while the exact replay test setup was corrected to send the same original token within 10 seconds and from the same device.

## 6. Reason

The AI suggestion matched the specification and sandbox evidence. The modification improved the test's setup and avoided testing replay with a newly rotated token.
