# Part E - Video Demonstration Outline

Target length: under three minutes.

## Actual test

Demonstrate PASS-01: rejoin limit and LOCKED behavior.

## Sandbox screen

Display a terminal/test-run view showing the sandbox requests and responses, with the candidate key and all tokens hidden.

## Exact API requests

1. Reset: `POST /sandbox/reset`, `X-Sim-Time: 2027-01-20T04:00:00Z`.
2. Session: `POST /sandbox/session`, body `{"candidate_id":"C-1"}`.
3. Join: `POST /v2/exams/MOCK-101/attempts` at `2027-01-20T04:25:00Z`.
4. Repeated network-down/rejoin:
   - Down 04:50:00Z, rejoin 04:50:31Z.
   - Down 04:51:00Z, rejoin 04:51:31Z.
   - Down 04:52:00Z, rejoin 04:52:31Z.
   - Down 04:53:30Z, rejoin 04:54:01Z.

## Actual responses

- The first three rejoins returned 200 with rejoin_count 1/2/3 and rejoins_remaining 2/1/0.
- The fourth returned 423 with `error.code: ATTEMPT_LOCKED`.

## Relevant specification

Sections 2.3.3, 2.5.3 c, and 2.6.

## Explanation

The fourth rejoin is a countable disconnected rejoin after rejoin_count is already 3. The specification requires the attempt to become LOCKED, so 423 ATTEMPT_LOCKED is correct.

## Failure definition

The test fails if the fourth rejoin returns 200, leaves the attempt ACTIVE, or another code/state that contradicts 423 ATTEMPT_LOCKED.
