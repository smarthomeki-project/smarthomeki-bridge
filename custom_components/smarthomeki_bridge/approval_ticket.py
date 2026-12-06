"""Single-use deferred approval tickets; no credentials or HA writes."""
import hashlib
import json
import secrets
import time

def fingerprint(payload):
    return hashlib.sha256(json.dumps(payload, sort_keys=True, allow_nan=False, separators=(",", ":")).encode()).hexdigest()

class ApprovalTicket:
    def __init__(self, user_id, payload, ttl=120):
        if not isinstance(user_id, str) or not user_id:
            raise ValueError("Missing requester")
        if not 0 < ttl <= 120:
            raise ValueError("Invalid expiry")
        self.id = secrets.token_hex(16)
        self.user_id = user_id
        self._payload = json.dumps(payload, sort_keys=True, allow_nan=False)
        self.digest = fingerprint(payload)
        self.expires = time.monotonic() + ttl
        self.status = "pending"

    def approve(self, proposal_id, administrator_id):
        if self.status != "pending" or time.monotonic() >= self.expires:
            raise ValueError("Approval unavailable")
        if proposal_id != self.id or administrator_id != self.user_id:
            raise ValueError("Approval identity mismatch")
        self.status = "approved"

    def consume(self, proposal_id, requester_id):
        if self.status != "approved" or time.monotonic() >= self.expires:
            raise ValueError("Execution unavailable")
        if proposal_id != self.id or requester_id != self.user_id:
            raise ValueError("Execution identity mismatch")
        payload = json.loads(self._payload)
        if fingerprint(payload) != self.digest:
            raise ValueError("Payload changed")
        self.status = "consumed"
        return payload
