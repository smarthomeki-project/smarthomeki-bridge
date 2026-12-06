import importlib.util
from pathlib import Path
import unittest

spec = importlib.util.spec_from_file_location("batch", Path(__file__).resolve().parents[1] / "custom_components/smarthomeki_bridge/batch.py")
batch = importlib.util.module_from_spec(spec)
spec.loader.exec_module(batch)

class LayoutTests(unittest.TestCase):
    def setUp(self):
        self.a = {"type": "markdown", "content": "A"}
        self.b = {"type": "markdown", "content": "B"}
        self.view = {"path": "home", "cards": [self.a, self.b]}
        self.other = {"path": "energy", "cards": []}
        self.config = {"views": [self.view, self.other]}

    def test_remove_view(self):
        op = {"kind": "remove_view", "path": "energy", "old_view": self.other}
        self.assertEqual(batch.plan(self.config, [op])["views"], [self.view])
        self.assertEqual(len(self.config["views"]), 2)

    def test_last_view(self):
        with self.assertRaises(ValueError):
            batch.plan({"views": [self.other]}, [{"kind": "remove_view", "path": "energy", "old_view": self.other}])

    def test_changed_view(self):
        with self.assertRaises(ValueError):
            batch.plan(self.config, [{"kind": "remove_view", "path": "energy", "old_view": {"path": "energy"}}])

    def test_move_card(self):
        op = {"kind": "move_card", "path": "home", "section": None, "old_card": self.a, "index": 1}
        self.assertEqual(batch.plan(self.config, [op])["views"][0]["cards"], [self.b, self.a])
        self.assertEqual(self.view["cards"], [self.a, self.b])

    def test_ambiguous_card(self):
        self.view["cards"].append(self.a)
        with self.assertRaises(ValueError):
            batch.plan(self.config, [{"kind": "move_card", "path": "home", "section": None, "old_card": self.a, "index": 1}])

    def test_invalid_destination(self):
        for index in (-1, 2, True):
            with self.assertRaises(ValueError):
                batch.plan(self.config, [{"kind": "move_card", "path": "home", "section": None, "old_card": self.a, "index": index}])
