import ast
import asyncio
from pathlib import Path
from types import SimpleNamespace
import unittest
from unittest.mock import AsyncMock, Mock

source = Path(__file__).resolve().parents[1] / "custom_components/smarthomeki_bridge/__init__.py"
nodes = [n for n in ast.parse(source.read_text()).body if isinstance(n, ast.AsyncFunctionDef) and n.name == "apply_approved"]

class DispatchTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.state = {"lock": asyncio.Lock(), "pending": {"id":"p","expires":120,"kind":"dashboard_batch"}, "results":{}}
        self.hass = SimpleNamespace(auth=SimpleNamespace(async_get_user=AsyncMock(return_value=SimpleNamespace(is_active=True,is_admin=True))), services=SimpleNamespace(async_call=AsyncMock()))
        self.write = AsyncMock(side_effect=self.save)
        self.clock = Mock(monotonic=Mock(return_value=100))
        env = {"time":self.clock,"apply_dashboard_approved":self.write,"record_audit":AsyncMock(),"_LOGGER":Mock()}
        exec(compile(ast.Module(body=nodes,type_ignores=[]),str(source),"exec"),env)
        self.apply = env["apply_approved"]

    async def save(self,hass,state,proposal,pid):
        state["results"][pid]={"status":"saved","saved":True}

    async def test_non_admin(self):
        self.hass.auth.async_get_user.return_value.is_admin=False
        await self.apply(self.hass,self.state,"p","u")
        self.write.assert_not_awaited()

    async def test_inactive(self):
        self.hass.auth.async_get_user.return_value.is_active=False
        await self.apply(self.hass,self.state,"p","u")
        self.write.assert_not_awaited()

    async def test_wrong_proposal(self):
        await self.apply(self.hass,self.state,"other","u")
        self.write.assert_not_awaited()

    async def test_expired(self):
        self.clock.monotonic.return_value=121
        await self.apply(self.hass,self.state,"p","u")
        self.write.assert_not_awaited()
        self.assertEqual(self.state["results"]["p"]["status"],"expired")

    async def test_concurrent_replay(self):
        await asyncio.gather(self.apply(self.hass,self.state,"p","u"),self.apply(self.hass,self.state,"p","u"))
        self.write.assert_awaited_once()
