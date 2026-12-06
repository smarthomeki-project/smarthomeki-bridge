import importlib.util
from pathlib import Path
import unittest
from unittest.mock import patch

spec = importlib.util.spec_from_file_location("approval_ticket", Path(__file__).resolve().parents[1] / "custom_components/smarthomeki_bridge/approval_ticket.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

class ApprovalTests(unittest.TestCase):
    def test_single_use(self):
        t = module.ApprovalTicket("admin", {"value": 1})
        with self.assertRaises(ValueError):
            t.consume(t.id, "admin")
        t.approve(t.id, "admin")
        self.assertEqual(t.consume(t.id, "admin"), {"value": 1})
        with self.assertRaises(ValueError):
            t.consume(t.id, "admin")

    def test_identity(self):
        t = module.ApprovalTicket("admin", {})
        with self.assertRaises(ValueError):
            t.approve(t.id, "other")
        with self.assertRaises(ValueError):
            t.approve("wrong", "admin")
        t.approve(t.id, "admin")
        with self.assertRaises(ValueError):
            t.consume(t.id, "other")

    def test_expiry(self):
        with patch.object(module.time, "monotonic", return_value=100):
            t = module.ApprovalTicket("admin", {}, ttl=10)
            t.approve(t.id, "admin")
        with patch.object(module.time, "monotonic", return_value=110):
            with self.assertRaises(ValueError):
                t.consume(t.id, "admin")

    def test_payload_snapshot(self):
        payload = {"value": [1]}
        t = module.ApprovalTicket("admin", payload)
        payload["value"].append(2)
        t.approve(t.id, "admin")
        self.assertEqual(t.consume(t.id, "admin"), {"value": [1]})

    def test_tampering(self):
        t = module.ApprovalTicket("admin", {"value": 1})
        t.approve(t.id, "admin")
        t._payload = '{"value": 2}'
        with self.assertRaises(ValueError):
            t.consume(t.id, "admin")
