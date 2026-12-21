from datetime import datetime, timezone, timedelta
from typing import Optional
import json
import requests

from config import EXAM_ID


class SandboxClient:
    def __init__(self, base_url: str, candidate_key: str, sim_time: str,
                 client_version: str = "4.2.0", device_id: str = "laptop-A"):
        if not candidate_key:
            raise ValueError("VIGIL_CANDIDATE_KEY is required")
        self.base_url = base_url.rstrip("/")
        self.candidate_key = candidate_key
        self.sim_time = sim_time
        self.client_version = client_version
        self.device_id = device_id
        self.session_token: Optional[str] = None
        self.exchange = []

    @staticmethod
    def ist_to_utc_iso(ist: str) -> str:
        dt = datetime.strptime(ist, "%Y-%m-%d %H:%M:%S")
        dt = dt.replace(tzinfo=timezone(timedelta(hours=5, minutes=30)))
        return dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    def set_sim_time(self, utc_iso: str) -> None:
        self.sim_time = utc_iso

    def _headers(self, include_auth: bool = True, include_device: bool = False,
                 include_session_headers: bool = True) -> dict:
        headers = {
            "X-Candidate-Key": self.candidate_key,
            "X-Sim-Time": self.sim_time,
            "Content-Type": "application/json",
        }
        if include_session_headers:
            headers["X-Client-Version"] = self.client_version
        if include_auth and self.session_token:
            headers["Authorization"] = f"Bearer {self.session_token}"
        if include_device:
            headers["X-Device-Id"] = self.device_id
        return headers

    @staticmethod
    def _redact(value):
        if isinstance(value, dict):
            return {key: ("[REDACTED]" if key.lower() in {
                "x-candidate-key", "authorization", "session_token",
                "rejoin_token"
            } else SandboxClient._redact(item)) for key, item in value.items()}
        if isinstance(value, list):
            return [SandboxClient._redact(item) for item in value]
        return value

    def _request(self, method: str, path: str, json_body=None, headers=None,
                 include_auth: bool = True, include_device: bool = False,
                 include_session_headers: bool = True):
        request_headers = headers or self._headers(
            include_auth=include_auth,
            include_device=include_device,
            include_session_headers=include_session_headers,
        )
        response = requests.request(
            method,
            f"{self.base_url}{path}",
            headers=request_headers,
            json=json_body,
            timeout=20,
        )
        try:
            response_body = response.json()
        except requests.exceptions.JSONDecodeError:
            response_body = {"raw": response.text}
        self.exchange.append({
            "method": method,
            "path": path,
            "x_sim_time": self.sim_time,
            "request_headers": self._redact(request_headers),
            "request_body": self._redact(json_body),
            "status": response.status_code,
            "response": self._redact(response_body),
        })
        return response.status_code, response_body

    def reset(self, utc_iso: str):
        self.set_sim_time(utc_iso)
        self.session_token = None
        return self._request("POST", "/sandbox/reset", json_body=None,
                             include_auth=False, include_device=False,
                             include_session_headers=False)

    def create_session(self, candidate_id: str = "C-1", utc_iso: Optional[str] = None):
        if utc_iso:
            self.set_sim_time(utc_iso)
        status, body = self._request(
            "POST",
            "/sandbox/session",
            json_body={"candidate_id": candidate_id},
            include_auth=False,
            include_device=False,
            include_session_headers=False,
        )
        if status in (200, 201):
            self.session_token = body.get("session_token")
        return status, body

    def join(self, idempotency_key: str, utc_iso: str,
             candidate_id: str = "C-1", consent: bool = True,
             device_id: Optional[str] = None):
        self.set_sim_time(utc_iso)
        headers = self._headers(include_auth=True, include_device=True)
        if device_id:
            headers["X-Device-Id"] = device_id
        headers["Idempotency-Key"] = idempotency_key
        body = {
            "candidate_id": candidate_id,
            "device": {"os": "windows", "fingerprint": "a3f9c1e7"},
            "consent": {"recording": consent},
        }
        return self._request("POST", f"/v2/exams/{EXAM_ID}/attempts",
                             json_body=body, headers=headers)

    def heartbeat(self, attempt_id: str, seq: int, utc_iso: str):
        self.set_sim_time(utc_iso)
        return self._request(
            "POST",
            f"/v2/attempts/{attempt_id}/heartbeat",
            json_body={"seq": seq, "sent_at": utc_iso},
        )

    def rejoin(self, attempt_id: str, rejoin_token: str, utc_iso: str,
               device_id: Optional[str] = None):
        self.set_sim_time(utc_iso)
        headers = self._headers(include_auth=True, include_device=True)
        if device_id:
            headers["X-Device-Id"] = device_id
        return self._request(
            "POST",
            f"/v2/attempts/{attempt_id}/rejoin",
            json_body={"rejoin_token": rejoin_token,
                       "device": {"os": "windows", "fingerprint": "a3f9c1e7"}},
            headers=headers,
        )

    def network_down(self, attempt_id: str, utc_iso: str):
        self.set_sim_time(utc_iso)
        return self._request(
            "POST",
            f"/sandbox/attempts/{attempt_id}/network-down",
            include_auth=False,
            include_device=False,
            include_session_headers=False,
        )

    def attempt_view(self, attempt_id: str, utc_iso: str):
        self.set_sim_time(utc_iso)
        return self._request(
            "GET",
            f"/sandbox/attempts/{attempt_id}",
            include_auth=False,
            include_device=False,
            include_session_headers=False,
        )

    def proctor(self, action: str, attempt_id: str, utc_iso: str):
        self.set_sim_time(utc_iso)
        action_paths = {
            "force_reconnect": "force-reconnect",
            "approve_device": "approve-device",
            "unlock": "unlock",
            "terminate": "terminate",
        }
        return self._request(
            "POST",
            f"/sandbox/proctor/attempts/{attempt_id}/{action_paths[action]}",
            include_auth=False,
            include_device=False,
            include_session_headers=False,
        )
