# Redacted Sandbox Evidence

All candidate keys, authorization tokens, session tokens, rejoin tokens, and idempotency keys are redacted. Request and response bodies below reflect the actual sandbox run.

| Test | Requests sent (UTC) | Spec expectation | Actual result | Verdict |
|---|---|---|---|---|
| Successful join and rejoin | RESET 04:00:00Z; session 04:00:00Z; join 04:25:00Z; network-down 04:50:00Z; rejoin 04:52:00Z | 201 join; 200 rejoin; ACTIVE; rejoin_count 1; remaining 2 | Join 201, `ends_at` 05:30:00Z. Rejoin 200, ACTIVE, count 1, remaining 2 | PASS |
| Rejoin window expiration | RESET 04:00:00Z; session 04:00:00Z; join 04:25:00Z; network-down 05:00:00Z; rejoin 05:05:31Z | 409 ATTEMPT_CLOSED; details.state AUTO_SUBMITTED | 409 ATTEMPT_CLOSED; `details.state`: `AUTO_SUBMITTED` | PASS |
| Rejoin rotation and replay | RESET 04:00:00Z; join 04:25:00Z; network-down 04:50:00Z; rejoin 04:50:20Z; replay 04:50:25Z | 200 on first rejoin and replay; replay count unchanged | Both 200; replay count remained 0 in this ACTIVE/resume setup | PASS |
| Device mismatch | RESET 04:00:00Z; join 04:25:00Z; network-down 04:50:00Z; rejoin with laptop-B 04:50:20Z | 403 DEVICE_MISMATCH; state/count unchanged | 403 DEVICE_MISMATCH | PASS |
| Rejoin limit and LOCKED | RESET 04:00:00Z; join 04:25:00Z; three disconnected rejoins at 04:50:31Z, 04:51:31Z, 04:52:31Z; fourth disconnected rejoin 04:54:01Z | Countable rejoins 1/2/3; fourth 423 ATTEMPT_LOCKED | First three 200 with count 1/2/3 and remaining 2/1/0; fourth 423 ATTEMPT_LOCKED | PASS |
| Terminal rejoin | RESET 04:00:00Z; join 04:25:00Z; terminate 04:50:00Z; rejoin 04:50:10Z | 409 ATTEMPT_CLOSED; details.state TERMINATED | 409 ATTEMPT_CLOSED; `details.state`: `TERMINATED` | PASS |

## Selected raw exchange (rejoin limit)

**Request**

```http
POST /sandbox/attempts/[REDACTED]/network-down
X-Sim-Time: 2027-01-20T04:53:30Z
X-Candidate-Key: [REDACTED]
```

**Response**

```json
{"attempt_id":"[REDACTED]","network":"down","state":"ACTIVE","last_heartbeat_at":"2027-01-20T04:53:21Z"}
```

**Fourth rejoin request**

```http
POST /v2/attempts/[REDACTED]/rejoin
X-Sim-Time: 2027-01-20T04:54:01Z
X-Device-Id: laptop-A
Authorization: Bearer [REDACTED]
```

**Fourth rejoin response**

```json
{"error":{"code":"ATTEMPT_LOCKED","message":"Rejoin limit reached; attempt is locked"}}
```
