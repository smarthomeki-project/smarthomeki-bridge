import importlib.util
from pathlib import Path
import sys
from types import ModuleType, SimpleNamespace
import unittest
from unittest.mock import AsyncMock, patch

class DraftTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        package = ModuleType("draft_test_package")
        package.__path__ = []
        self.validator = SimpleNamespace(preview=AsyncMock())
        package.automation_validation = self.validator
        modules = patch.dict(sys.modules, {"draft_test_package": package})
        modules.start()
        self.addCleanup(modules.stop)
        spec = importlib.util.spec_from_file_location("draft_test_package.automation_draft", Path(__file__).resolve().parents[1] / "custom_components/smarthomeki_bridge/automation_draft.py")
        self.module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.module)
        self.args = {"automation_id": "test", "config": {"alias": "Test", "initial_state": True}}
        self.exists = AsyncMock(return_value=False)

    async def test_disabled_copy(self):
        result = await self.module.prepare(None, self.args, self.exists)
        self.assertFalse(result["config"]["initial_state"])
        self.assertTrue(self.args["config"]["initial_state"])
        self.assertEqual(result["config"]["id"], "test")
        self.assertFalse(result["saved"])
        self.assertFalse(result["activated"])
        self.assertEqual(self.validator.preview.await_count, 2)

    async def test_existing_rejected(self):
        self.exists.return_value = True
        with self.assertRaises(ValueError):
            await self.module.prepare(None, self.args, self.exists)
        self.assertEqual(self.validator.preview.await_count, 1)

    async def test_lookup_failure(self):
        self.exists.side_effect = RuntimeError("lookup failed")
        with self.assertRaises(RuntimeError):
            await self.module.prepare(None, self.args, self.exists)

    async def test_validation_failure(self):
        self.validator.preview.side_effect = ValueError("invalid")
        with self.assertRaises(ValueError):
            await self.module.prepare(None, self.args, self.exists)
        self.exists.assert_not_awaited()
