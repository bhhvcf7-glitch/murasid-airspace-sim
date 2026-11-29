"""اختبار دخان للسطر الأمري: يتأكد أن التشغيل الكامل الصغير ينتج كل المخرجات وملف replay سليماً."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class TestCliSmoke(unittest.TestCase):
    def test_small_run_writes_outputs(self):
        with tempfile.TemporaryDirectory() as d:
            replay = os.path.join(d, "replay.json")
            cmd = [sys.executable, os.path.join(ROOT, "murasid_sim.py"), "--out", d, "--n-train", "60", "--n-val", "30",
                   "--n-test", "20", "--n-bg-long", "8", "--seeds", "1", "--export-replay", replay]
            r = subprocess.run(cmd, capture_output=True, text=True, cwd=ROOT)
            self.assertEqual(r.returncode, 0, r.stderr[-800:])
            for f in ("results.md", "results.csv", "run_meta.json", "froc.png"):
                self.assertTrue(os.path.getsize(os.path.join(d, f)) > 0, f)
            data = json.loads(Path(replay).read_text(encoding="utf-8"))
            self.assertEqual(set(data["scenarios"]), {"clear", "dust", "wind", "silent"})
            for sc in data["scenarios"].values():
                self.assertEqual(len(sc["frames"]), 120)
                self.assertTrue(all(len(f) == 6 and 0 <= min(f[1:]) and max(f[1:]) <= 1 for f in sc["frames"]))
            meta = json.loads(Path(d, "run_meta.json").read_text(encoding="utf-8"))
            self.assertIn("script_sha256_16", meta)


if __name__ == "__main__":
    unittest.main()
