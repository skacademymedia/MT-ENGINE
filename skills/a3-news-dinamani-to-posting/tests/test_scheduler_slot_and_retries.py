import json
import subprocess
import sys
import tempfile
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
RUNNER = ROOT / "scripts/run_once.py"
FIXTURE = ROOT / "tests/fixtures/dinamani_sample.xml"


class RunnerTests(unittest.TestCase):
    def test_offline_run_has_no_side_effects(self):
        result = subprocess.run([sys.executable, str(RUNNER), "--mode", "DRY_RUN", "--fixture", str(FIXTURE),
                                 "--slot", "T1", "--run-id", "offline-T1"], check=True, capture_output=True, text=True)
        payload = json.loads(result.stdout)
        self.assertEqual(payload["external_side_effects"], 0)
        self.assertEqual(payload["disposition"], "OFFLINE_FIXTURE_PARSED")

    def test_production_mode_is_blocked(self):
        result = subprocess.run([sys.executable, str(RUNNER), "--mode", "AUTHORIZED_PRODUCTION",
                                 "--slot", "T1", "--run-id", "blocked-production"], capture_output=True, text=True)
        self.assertEqual(result.returncode, 3)
        self.assertEqual(json.loads(result.stdout)["disposition"], "BLOCKED")

    def test_live_feed_mode_blocks_empty_unapproved_manifest(self):
        with tempfile.TemporaryDirectory() as directory:
            manifest = Path(directory) / "empty-feed-manifest.json"
            manifest.write_text(json.dumps({"feed_urls": []}), encoding="utf-8")
            result = subprocess.run([sys.executable, str(RUNNER), "--mode", "DRY_RUN", "--feed-manifest", str(manifest),
                                     "--slot", "T1", "--run-id", "no-approved-feed"], capture_output=True, text=True)
            self.assertEqual(result.returncode, 2)
            self.assertIn("no owner-approved", json.loads(result.stdout)["reason"])


if __name__ == "__main__":
    unittest.main()
