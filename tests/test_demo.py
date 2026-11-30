import json
import subprocess
import sys
import unittest
from pathlib import Path


class DemoTests(unittest.TestCase):
    def test_demo_builds_isolated_fictional_dashboard(self):
        root = Path(__file__).resolve().parents[1]
        result = subprocess.run([sys.executable, "scripts/demo.py"], cwd=root,
                                capture_output=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        demo = root / "output" / "demo"
        data = json.loads((demo / "data" / "matches.json").read_text(encoding="utf-8"))
        self.assertTrue(data["is_demo"])
        self.assertEqual(data["n_offers"], 3)
        self.assertTrue(all(offer["source"] == "demo" for offer in data["offers"]))
        self.assertIn('name="app-mode" content="demo"',
                      (demo / "index.html").read_text(encoding="utf-8"))
        self.assertTrue((demo / "app.js").exists())
        self.assertTrue((demo / "style.css").exists())


if __name__ == "__main__":
    unittest.main()
