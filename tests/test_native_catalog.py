import importlib.util
from pathlib import Path
from types import SimpleNamespace
import sys
import unittest
from unittest.mock import AsyncMock, Mock, patch

spec = importlib.util.spec_from_file_location("native_catalog", Path(__file__).resolve().parents[1] / "custom_components/smarthomeki_bridge/native_catalog.py")
catalog = importlib.util.module_from_spec(spec)
spec.loader.exec_module(catalog)

class CatalogTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.user = SimpleNamespace(is_active=True, is_admin=True)
        self.hass = SimpleNamespace(auth=SimpleNamespace(async_get_user=AsyncMock(return_value=self.user)))
        self.context = SimpleNamespace(user_id="admin")
        self.api = SimpleNamespace(tools=[SimpleNamespace(name="example", annotations=SimpleNamespace(read_only=False, destructive=True, open_world=False))], async_call_tool=AsyncMock())
        self.llm = SimpleNamespace(async_get_api=AsyncMock(return_value=self.api), LLMContext=Mock())
        self.modules = patch.dict(sys.modules, {"homeassistant": SimpleNamespace(), "homeassistant.helpers": SimpleNamespace(llm=self.llm)})
        self.modules.start()
        self.addCleanup(self.modules.stop)

    async def test_discovery_only(self):
        result = await catalog.discover(self.hass, self.context)
        self.assertFalse(result["executed"])
        self.assertEqual(result["tools"][0]["name"], "example")
        self.assertFalse(result["tools"][0]["read_only"])
        self.api.async_call_tool.assert_not_awaited()

    async def test_non_admin(self):
        self.user.is_admin = False
        with self.assertRaises(ValueError):
            await catalog.discover(self.hass, self.context)
        self.llm.async_get_api.assert_not_awaited()

    async def test_inactive(self):
        self.user.is_active = False
        with self.assertRaises(ValueError):
            await catalog.discover(self.hass, self.context)
        self.llm.async_get_api.assert_not_awaited()

    async def test_missing_context(self):
        with self.assertRaises(ValueError):
            await catalog.discover(self.hass, None)
        self.llm.async_get_api.assert_not_awaited()
