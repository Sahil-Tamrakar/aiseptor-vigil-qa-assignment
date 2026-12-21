# Vigil Specification Notes (v1.4)

## Source of truth
- Section 2 of the assignment PDF is the only source of truth.
- Section 4 documents the practice sandbox and is used for setup and execution.

## Joining
- Lobby: S - 10 minutes through S + late_join_grace, excluding the upper endpoint.
- Exam start: S = 2027-01-20 10:00:00 IST = 2027-01-20 04:30:00Z.
- Lobby opens 09:50 IST = 04:20Z.
- Last instant inside the join window is 10:14:59.999 IST = 04:44:59.999Z.
- At 10:15:00 IST = 04:45:00Z, join is closed.
- FIXED_END: every joined attempt ends at S + 60 minutes = 11:00 IST = 05:30Z.
- clock_started_at is later of S and join time.
- Recording consent is mandatory.
- A valid join creates 201. Terminal attempts cannot be re-opened.

## Connection and timing
- 4.2.0+: heartbeat interval 10 seconds, disconnect threshold 30 seconds, rejoin window 300 seconds.
- 4.1.x: heartbeat interval 15 seconds, disconnect threshold 45 seconds, rejoin window 120 seconds.
- Below 4.0.0: join 426 CLIENT_UPGRADE_REQUIRED.
- Accepted heartbeat requires seq strictly greater than the last accepted seq.
- Duplicate/non-increasing heartbeat: 200 accepted false.
- Heartbeat to DISCONNECTED: 409 RESUME_REQUIRED.
- Heartbeat to LOCKED: 423 ATTEMPT_LOCKED.
- Heartbeat to terminal: 409 ATTEMPT_CLOSED.
- DISCONNECTED mark does not move the exam clock or ends_at.
- A DISCONNECTED attempt closes at the earlier of rejoin-window end or ends_at.
- Rejoin-window end includes its last second; an exact end instant and all times before next-second start are accepted.
- The attempt is auto-submitted one second after the window ends.
- At ends_at or later, rejoin is ATTEMPT_CLOSED regardless of an open rejoin window.

## Rejoin
- Successful rejoin rotates rejoin_token.
- Rejoin from DISCONNECTED increments rejoin_count.
- Rejoin while ACTIVE is a resume and does not increment rejoin_count.
- A replay of the same token within 10 seconds from the same device returns the same 200 response and does not increment rejoin_count.
- Maximum rejoin_count is max_rejoins 3 plus unlock grants.
- When the limit is reached, the next rejoin from DISCONNECTED is 423 and changes state to LOCKED.
- Unlock changes LOCKED to DISCONNECTED and adds one extra rejoin. The rejoin window restarts at unlock.
- Force reconnect rejoin never counts or causes locking.
- Device mismatch is 403 DEVICE_MISMATCH; state/count/window do not change.
- Terminal rejoin 409 ATTEMPT_CLOSED. LOCKED rejoin 423 ATTEMPT_LOCKED.
- Rejoin accepts an expired session token if rejoin_token is valid and returns a fresh session_token.

## API and error rules
- Authorization is used on every API request except rejoin's expired-token exception.
- Ownership mismatch is 404 ATTEMPT_NOT_FOUND, never 403.
- Every error uses error.code, error.message, and optional error.details.
- Join window: 425 before lobby; 403 after closed window.
- At exact join-window opening, join is accepted.
- At exact join-window closing instant, join is not accepted.

## Sandbox execution rules
- X-Sim-Time is UTC ISO 8601 ending Z.
- Simulated time only moves forward until reset.
- Reset clears attempts/sessions and sets clock.
- Network-down stops automatic heartbeats.
- Manual heartbeats are required after network-down.
- Automatic heartbeats resume after successful rejoin.
