import json
from pathlib import Path

import pytest

from config import BASE_URL, CANDIDATE_KEY
from sandbox_client import SandboxClient


EVIDENCE_PATH = Path(__file__).resolve().parents[1] / "evidence" / "sandbox_test_results.json"
CASE_NAMES = {
    "test_successful_join_and_rejoin": "Successful join and rejoin",
    "test_rejoin_window_expiration": "Rejoin window expiration",
    "test_rejoin_token_rotation_and_replay": "Rejoin rotation and replay",
    "test_device_mismatch": "Device mismatch",
    "test_rejoin_limit_and_locked": "Rejoin limit and LOCKED",
    "test_terminal_attempt": "Terminal attempt",
}


def _read_evidence():
    if not EVIDENCE_PATH.exists():
        return {"test_cases": [], "exchanges": []}
    try:
        existing = json.loads(EVIDENCE_PATH.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return {"test_cases": [], "exchanges": []}
    if isinstance(existing, list):
        return {"test_cases": [], "exchanges": existing}
    existing.setdefault("test_cases", [])
    existing.setdefault("exchanges", [])
    return existing


@pytest.fixture
def sandbox():
    if not CANDIDATE_KEY:
        pytest.skip("VIGIL_CANDIDATE_KEY is not configured")
    client = SandboxClient(
        base_url=BASE_URL,
        candidate_key=CANDIDATE_KEY,
        sim_time="2027-01-20T04:00:00Z",
    )
    yield client
    EVIDENCE_PATH.parent.mkdir(parents=True, exist_ok=True)
    evidence = _read_evidence()
    evidence["exchanges"].extend(client.exchange)
    EVIDENCE_PATH.write_text(json.dumps(evidence, indent=2), encoding="utf-8")


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    setattr(item, "rep_" + report.when, report)


def pytest_sessionfinish(session, exitstatus):
    cases = []
    counts = {"passed": 0, "failed": 0, "skipped": 0}
    for item in session.items:
        reports = [
            getattr(item, "rep_" + phase, None)
            for phase in ("setup", "call", "teardown")
        ]
        reports = [report for report in reports if report is not None]
        report = next((item_report for item_report in reports
                       if item_report.outcome == "failed"), None)
        if report is None:
            report = next((item_report for item_report in reports
                           if item_report.outcome == "skipped"), None)
        outcome = report.outcome if report else "passed"
        counts[outcome] = counts.get(outcome, 0) + 1
        cases.append({
            "case": CASE_NAMES.get(item.name, item.name),
            "result": {"passed": "PASS", "failed": "FAIL", "skipped": "BLOCKED"}.get(
                outcome, "UNCLEAR"
            ),
        })

    evidence = _read_evidence()
    evidence["execution_status"] = (
        f"{counts['passed']}_passed_{counts['failed']}_failed_"
        f"{counts['skipped']}_skipped"
    )
    evidence["test_cases"] = cases
    EVIDENCE_PATH.parent.mkdir(parents=True, exist_ok=True)
    EVIDENCE_PATH.write_text(json.dumps(evidence, indent=2), encoding="utf-8")
