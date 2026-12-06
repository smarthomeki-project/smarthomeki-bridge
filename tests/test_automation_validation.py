import importlib.util
from pathlib import Path
import sys
import types
import unittest
from unittest.mock import AsyncMock, patch

spec = importlib.util.spec_from_file_location("automation_validation", Path(__file__).resolve().parents[1] / "custom_components/smarthomeki_bridge/automation_validation.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

class AutomationPreviewTests(unittest.IsolatedAsyncioTestCase):
    async def test_invalid_arguments(self):
        for args in ({}, {"automation_id": "../bad", "config": {}}, {"automation_id": "test", "config": []}, {"automation_id": "test", "config": {"id": "other"}}, {"automation_id": "test", "config": {"description": "x" * 51000}}):
            with self.subTest(args_type=type(args)):
                with self.assertRaises(ValueError):
                    await module.preview(None, args)

    async def test_preview_does_not_mutate_draft(self):
        async def validate(hass, key, draft):
            draft["alias"] = "changed"
        validator = AsyncMock(side_effect=validate)
        fake = types.ModuleType("homeassistant.components.automation.config")
        fake.async_validate_config_item = validator
        config = {"alias": "original"}
        with patch.dict(sys.modules, {fake.__name__: fake}):
            result = await module.preview(None, {"automation_id": "test", "config": config})
        self.assertEqual(config, {"alias": "original"})
        self.assertFalse(result["saved"])
        self.assertFalse(result["activated"])
        validator.assert_awaited_once()

    async def test_validator_failure_propagates(self):
        fake = types.ModuleType("homeassistant.components.automation.config")
        fake.async_validate_config_item = AsyncMock(side_effect=ValueError("invalid"))
        with patch.dict(sys.modules, {fake.__name__: fake}):
            with self.assertRaisesRegex(ValueError, "invalid"):
                await module.preview(None, {"automation_id": "test", "config": {}})
