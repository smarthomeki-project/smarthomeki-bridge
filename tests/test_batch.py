import importlib.util
from pathlib import Path
import unittest

spec = importlib.util.spec_from_file_location("batch", Path(__file__).resolve().parents[1] / "custom_components/smarthomeki_bridge/batch.py")
batch = importlib.util.module_from_spec(spec)
spec.loader.exec_module(batch)

class BatchTests(unittest.TestCase):
    def setUp(self):
        self.config = {"views": [{"path": "home", "title": "Home", "cards": []}]}

    def test_batch(self):
        result = batch.plan(self.config, [
            {"kind": "add_view", "path": "example", "title": "Example"},
            {"kind": "rename_view", "path": "example", "title": "New"},
            {"kind": "move_view", "path": "example", "index": 0},
        ])
        self.assertEqual(result["views"][0]["title"], "New")
        self.assertEqual(len(self.config["views"]), 1)

    def test_duplicate_rejected(self):
        with self.assertRaises(ValueError):
            batch.plan(self.config, [{"kind": "add_view", "path": "home", "title": "Duplicate"}])

    def test_invalid_batch_leaves_original(self):
        before = batch.fingerprint(self.config)
        with self.assertRaises(ValueError):
            batch.plan(self.config, [
                {"kind": "rename_view", "path": "home", "title": "Changed"},
                {"kind": "delete_view", "path": "home"},
            ])
        self.assertEqual(before, batch.fingerprint(self.config))

    def test_limit(self):
        with self.assertRaises(ValueError):
            batch.plan(self.config, [{"kind": "rename_view", "path": "home", "title": "X"}] * 21)

if __name__ == "__main__":
    unittest.main()
