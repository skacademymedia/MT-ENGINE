import json
import os
import stat
import subprocess
import sys
import tempfile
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
        self.assertEqual(payload["result"]["external_side_effects"], 0)
        self.assertEqual(payload["result"]["disposition"], "OFFLINE_FIXTURE_PARSED")

    def test_production_mode_is_blocked(self):
        child_env = os.environ.copy()
        child_env["A3_NE_PRODUCTION_WRITE_ENABLED"] = "true"
        result = subprocess.run([sys.executable, str(RUNNER), "--mode", "AUTHORIZED_PRODUCTION",
                                 "--slot", "T1", "--run-id", "blocked-production"],
                                capture_output=True, text=True, env=child_env)
        self.assertEqual(result.returncode, 3)
        payload = json.loads(result.stdout)
        self.assertEqual(payload["result"]["disposition"], "BLOCKED")
        self.assertIn("code-controlled", payload["result"]["blockers"][0])
        self.assertEqual(payload["result"]["external_side_effects"], 0)

    def test_pilot_needs_verified_provider_factory_before_any_live_work(self):
        result = subprocess.run([sys.executable, str(RUNNER), "--mode", "NONPUBLISHING_PILOT",
                                 "--feed-manifest", str(ROOT / "references/dinamani_feeds.json"),
                                 "--slot", "T1", "--run-id", "no-provider"], capture_output=True, text=True)
        self.assertEqual(result.returncode, 5)
        payload = json.loads(result.stdout)
        self.assertEqual(payload["result"]["disposition"], "BLOCKED")
        self.assertEqual(payload["result"]["external_side_effects"], 0)

    def test_machine_and_human_audit_outputs_are_redacted_and_private(self):
        with tempfile.TemporaryDirectory() as directory:
            manifest = Path(directory) / "run.json"
            audit = Path(directory) / "run.txt"
            result = subprocess.run([sys.executable, str(RUNNER), "--mode", "DRY_RUN", "--fixture", str(FIXTURE),
                                     "--slot", "T2", "--run-id", "audit-run", "--manifest-out", str(manifest),
                                     "--audit-out", str(audit)], check=True, capture_output=True, text=True)
            payload = json.loads(manifest.read_text(encoding="utf-8"))
            self.assertEqual(payload["schema_version"], "a3-ne-run-manifest-v1")
            self.assertEqual(payload["run_id"], "audit-run")
            self.assertEqual(payload["result"]["disposition"], "OFFLINE_FIXTURE_PARSED")
            self.assertIn("A3 News Engine V1.3 run audit", audit.read_text(encoding="utf-8"))
            self.assertNotIn("குடிநீர்", manifest.read_text(encoding="utf-8"))
            if os.name == "posix":
                self.assertEqual(stat.S_IMODE(manifest.stat().st_mode), 0o600)
                self.assertEqual(stat.S_IMODE(audit.stat().st_mode), 0o600)

    def test_live_feed_mode_blocks_empty_unapproved_manifest(self):
        with tempfile.TemporaryDirectory() as directory:
            manifest = Path(directory) / "empty-feed-manifest.json"
            manifest.write_text(json.dumps({"feed_urls": []}), encoding="utf-8")
            result = subprocess.run([sys.executable, str(RUNNER), "--mode", "DRY_RUN", "--feed-manifest", str(manifest),
                                     "--slot", "T1", "--run-id", "no-approved-feed"], capture_output=True, text=True)
            self.assertEqual(result.returncode, 2)
            self.assertIn("no owner-approved", json.loads(result.stdout)["result"]["reason"])


if __name__ == "__main__":
    unittest.main()
