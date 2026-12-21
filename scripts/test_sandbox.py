import uuid
import pytest


def _reset_and_join(sandbox, candidate_id="C-1"):
    sandbox.reset("2027-01-20T04:00:00Z")
    _, session = sandbox.create_session(candidate_id, "2027-01-20T04:00:00Z")
    status, join = sandbox.join(
        str(uuid.uuid4()),
        "2027-01-20T04:25:00Z",
        candidate_id=candidate_id,
    )
    assert status == 201
    return join


def test_successful_join_and_rejoin(sandbox):
    join = _reset_and_join(sandbox)
    attempt_id = join["attempt_id"]
    rejoin_token = join["rejoin_token"]
    sandbox.network_down(attempt_id, "2027-01-20T04:50:00Z")
    status, body = sandbox.rejoin(attempt_id, rejoin_token, "2027-01-20T04:52:00Z")
    assert status == 200
    assert body["state"] == "ACTIVE"
    assert body["rejoin_count"] == 1
    assert body["rejoins_remaining"] == 2


def test_rejoin_window_expiration(sandbox):
    join = _reset_and_join(sandbox)
    attempt_id = join["attempt_id"]
    sandbox.network_down(attempt_id, "2027-01-20T05:00:00Z")
    status, body = sandbox.rejoin(attempt_id, join["rejoin_token"], "2027-01-20T05:05:31Z")
    assert status == 409
    assert body["error"]["code"] == "ATTEMPT_CLOSED"
    assert body["error"]["details"]["state"] == "AUTO_SUBMITTED"


def test_rejoin_token_rotation_and_replay(sandbox):
    join = _reset_and_join(sandbox)
    attempt_id = join["attempt_id"]
    sandbox.network_down(attempt_id, "2027-01-20T04:50:00Z")
    status, first = sandbox.rejoin(attempt_id, join["rejoin_token"], "2027-01-20T04:50:20Z")
    assert status == 200
    second_status, replay = sandbox.rejoin(
        attempt_id, join["rejoin_token"], "2027-01-20T04:50:25Z"
    )
    assert second_status == 200
    assert replay["rejoin_count"] == first["rejoin_count"]
    assert replay["rejoin_token"] == first["rejoin_token"]


def test_device_mismatch(sandbox):
    join = _reset_and_join(sandbox)
    attempt_id = join["attempt_id"]
    sandbox.network_down(attempt_id, "2027-01-20T04:50:00Z")
    status, body = sandbox.rejoin(
        attempt_id, join["rejoin_token"], "2027-01-20T04:50:20Z",
        device_id="laptop-B",
    )
    assert status == 403
    assert body["error"]["code"] == "DEVICE_MISMATCH"


def test_rejoin_limit_and_locked(sandbox):
    join = _reset_and_join(sandbox)
    attempt_id = join["attempt_id"]
    token = join["rejoin_token"]
    for i in range(3):
        network_down_time = f"2027-01-20T04:{50+i}:00Z"
        rejoin_time = f"2027-01-20T04:{50+i}:31Z"
        sandbox.network_down(attempt_id, network_down_time)
        status, body = sandbox.rejoin(
            attempt_id, token, rejoin_time
        )
        print(
            f"Rejoin {i + 1}: POST /v2/attempts/[attempt-id]/rejoin "
            f"X-Sim-Time={rejoin_time} -> HTTP {status}, "
            f"rejoin_count={body.get('rejoin_count')}, "
            f"rejoins_remaining={body.get('rejoins_remaining')}"
        )
        assert status == 200
        token = body["rejoin_token"]
    sandbox.network_down(attempt_id, "2027-01-20T04:53:30Z")
    rejoin_time = "2027-01-20T04:54:01Z"
    status, body = sandbox.rejoin(attempt_id, token, rejoin_time)
    error = body.get("error", {})
    print(
        "Rejoin 4: POST /v2/attempts/[attempt-id]/rejoin "
        f"X-Sim-Time={rejoin_time} -> HTTP {status}, "
        f"error.code={error.get('code')}"
    )
    assert status == 423
    assert body["error"]["code"] == "ATTEMPT_LOCKED"


def test_terminal_attempt(sandbox):
    join = _reset_and_join(sandbox)
    attempt_id = join["attempt_id"]
    status, _ = sandbox.proctor("terminate", attempt_id, "2027-01-20T04:50:00Z")
    assert status == 200
    status, body = sandbox.rejoin(
        attempt_id, join["rejoin_token"], "2027-01-20T04:50:10Z"
    )
    assert status == 409
    assert body["error"]["code"] == "ATTEMPT_CLOSED"
    assert body["error"]["details"]["state"] == "TERMINATED"
