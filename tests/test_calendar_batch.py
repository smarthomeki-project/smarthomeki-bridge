import importlib.util
from pathlib import Path
from types import SimpleNamespace
import unittest
from unittest.mock import AsyncMock

spec = importlib.util.spec_from_file_location("calendar_batch", Path(__file__).resolve().parents[1] / "custom_components/smarthomeki_bridge/calendar_batch.py")
batch = importlib.util.module_from_spec(spec)
spec.loader.exec_module(batch)

class CalendarTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.hass = SimpleNamespace(config=SimpleNamespace(time_zone="Europe/Vienna"))
        self.a = {"summary":"A","start":"2099-01-01","end":"2099-01-02"}
        self.b = {"summary":"B","start":"2099-01-02","end":"2099-01-03"}
        self.validate = AsyncMock()
        self.create = AsyncMock()

    async def test_success(self):
        result = await batch.execute(self.hass, {"events":[self.a,self.b]}, self.validate,self.create)
        self.assertEqual(result["completed"], [0,1])
        self.assertEqual(self.create.await_count, 2)

    async def test_duplicate(self):
        with self.assertRaises(ValueError):
            await batch.execute(self.hass, {"events":[self.a,self.a]},self.validate,self.create)
        self.create.assert_not_awaited()

    async def test_past(self):
        with self.assertRaises(ValueError):
            await batch.preview(self.hass, {"events":[{"summary":"old","start":"2000-01-01","end":"2000-01-02"}]},self.validate)

    async def test_uncertain(self):
        self.create.side_effect = [None, RuntimeError("network")]
        result = await batch.execute(self.hass, {"events":[self.a,self.b]},self.validate,self.create)
        self.assertEqual(result["status"],"uncertain")
        self.assertEqual(result["completed"],[0])
        self.assertEqual(result["uncertain_index"],1)

    async def test_partial(self):
        self.validate.side_effect = [None,None,None,ValueError("duplicate")]
        result = await batch.execute(self.hass, {"events":[self.a,self.b]},self.validate,self.create)
        self.assertEqual(result["status"],"partial")
        self.assertEqual(result["remaining"],[1])
        self.assertEqual(self.create.await_count,1)
