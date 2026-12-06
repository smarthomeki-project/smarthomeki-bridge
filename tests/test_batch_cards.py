import importlib.util
from pathlib import Path
import unittest

spec = importlib.util.spec_from_file_location("batch", Path(__file__).resolve().parents[1] / "custom_components/smarthomeki_bridge/batch.py")
batch = importlib.util.module_from_spec(spec)
spec.loader.exec_module(batch)

class CardTests(unittest.TestCase):
    def test_replace_and_remove(self):
        old = {"type": "markdown", "content": "old"}
        new = {"type": "markdown", "content": "new"}
        config = {"views": [{"path": "example", "cards": [old]}]}
        result = batch.plan(config, [
            {"kind": "replace_card", "path": "example", "section": None, "old_card": old, "card": new},
            {"kind": "remove_card", "path": "example", "section": None, "old_card": new},
        ])
        self.assertEqual(result["views"][0]["cards"], [])
        self.assertEqual(config["views"][0]["cards"], [old])

    def test_ambiguous_card(self):
        card = {"type": "markdown"}
        config = {"views": [{"path": "example", "cards": [card, card]}]}
        with self.assertRaises(ValueError):
            batch.plan(config, [{"kind": "remove_card", "path": "example", "section": None, "old_card": card}])

    def test_section(self):
        config = {"views": [{"path": "example", "sections": [{"cards": []}]}]}
        card = {"type": "markdown"}
        result = batch.plan(config, [{"kind": "add_card", "path": "example", "section": 0, "card": card}])
        self.assertEqual(result["views"][0]["sections"][0]["cards"], [card])
