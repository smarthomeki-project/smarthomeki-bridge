import ast
from pathlib import Path
import copy
import unittest
from unittest.mock import AsyncMock, Mock
from datetime import datetime, timezone

source = Path(__file__).resolve().parents[1] / "custom_components/smarthomeki_bridge/__init__.py"
tree = ast.parse(source.read_text())
nodes = [n for n in tree.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name == "apply_dashboard_approved"]

class PersistenceTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.current = {"views": [{"path": "home"}]}
        self.new = {"views": [{"path": "home"}, {"path": "energy"}]}
        self.dashboard = Mock(async_save=AsyncMock())
        self.backup = Mock(async_save=AsyncMock())
        self.get = AsyncMock(side_effect=[(self.dashboard, self.current), (self.dashboard, self.new)])
        self.state = {"dashboard_id": "test", "results": {}}
        self.proposal = {"kind": "dashboard_batch", "base_hash": repr(self.current), "operations": []}
        env = {"get_config": self.get, "digest": repr, "copy": copy,
               "batch": Mock(plan=Mock(return_value=self.new)), "Store": Mock(return_value=self.backup),
               "datetime": datetime, "timezone": timezone, "_LOGGER": Mock()}
        exec(compile(ast.Module(body=nodes, type_ignores=[]), str(source), "exec"), env)
        self.apply = env["apply_dashboard_approved"]

    async def test_success(self):
        await self.apply(None, self.state, self.proposal, "abc")
        self.assertEqual(self.state["results"]["abc"]["status"], "saved")
        self.backup.async_save.assert_awaited_once()

    async def test_backup_failure_prevents_write(self):
        self.backup.async_save.side_effect = OSError()
        with self.assertRaises(OSError):
            await self.apply(None, self.state, self.proposal, "abc")
        self.dashboard.async_save.assert_not_awaited()

    async def test_uncertain_write_preserves_backup(self):
        self.dashboard.async_save.side_effect = OSError()
        await self.apply(None, self.state, self.proposal, "abc")
        result = self.state["results"]["abc"]
        self.assertEqual(result["status"], "uncertain")
        self.assertIsNone(result["saved"])
        self.assertEqual(result["backup_id"], "abc")

    async def test_verification_mismatch(self):
        self.get.side_effect = [(self.dashboard, self.current), (self.dashboard, self.current)]
        await self.apply(None, self.state, self.proposal, "abc")
        self.assertEqual(self.state["results"]["abc"]["status"], "uncertain")

    async def test_stale_proposal(self):
        self.proposal["base_hash"] = "stale"
        with self.assertRaises(ValueError):
            await self.apply(None, self.state, self.proposal, "abc")
        self.backup.async_save.assert_not_awaited()
        self.dashboard.async_save.assert_not_awaited()
