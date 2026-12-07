import hashlib
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
import sys
import tempfile
from dataclasses import replace
from types import SimpleNamespace
import unittest

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "tests"))
from copy_builder import EditorialDraft
from evaluate_and_deduplicate import EditorialDecision
from feed_fetch_and_parse import FeedItem
from ledger_contract import LedgerCapabilities, LedgerError, StoryReservation, format_post_id, parse_post_id
from orchestrator import PilotContext, PilotReadiness, PilotServices, run_nonpublishing_pilot
from sheets_adapter import EXPECTED_ACCOUNT_IDS, EXPECTED_HEADERS, IsolatedPilotContract
from support.atomic_sqlite_fixture_ledger import AtomicSQLiteFixtureLedger


class AtomicLedgerTests(unittest.TestCase):
    def test_fixture_writer_lease_serializes_cloud_window(self):
        with tempfile.TemporaryDirectory() as directory:
            db_path = Path(directory) / "fixture.sqlite"

            def acquire(index):
                ledger = AtomicSQLiteFixtureLedger(db_path)
                slot, run_id = f"T{index + 1}", f"independent-{index}"
                return ledger, slot, run_id, ledger.acquire_writer_lease("2026-12-07", slot, run_id)

            with ThreadPoolExecutor(max_workers=4) as pool:
                attempts = list(pool.map(acquire, range(4)))
            winners = [attempt for attempt in attempts if attempt[3]]
            self.assertEqual(len(winners), 1)
            ledger, slot, run_id, _ = winners[0]
            ledger.release_writer_lease("2026-12-07", slot, run_id)
            retry = AtomicSQLiteFixtureLedger(db_path)
            self.assertTrue(retry.acquire_writer_lease("2026-12-07", "T4", "after-release"))
            retry.release_writer_lease("2026-12-07", "T4", "after-release")

    def test_fixture_ledger_caps_concurrent_reservations_and_preserves_global_ids_after_restart(self):
        with tempfile.TemporaryDirectory() as directory:
            db_path = Path(directory) / "fixture.sqlite"
            first = AtomicSQLiteFixtureLedger(db_path)

            def reserve(index):
                try:
                    return AtomicSQLiteFixtureLedger(db_path).reserve_story(
                        "2026-12-07", f"fingerprint-{index}", f"run-{index}")
                except ValueError as exc:
                    self.assertIn("quota exhausted", str(exc))
                    return None

            with ThreadPoolExecutor(max_workers=8) as pool:
                reservations = list(pool.map(reserve, range(8)))
            successful = [item for item in reservations if item is not None]
            self.assertEqual(len(successful), 5)
            self.assertEqual(first.accepted_story_count("2026-12-07"), 5)
            post_ids = [post_id for item in successful for post_id in item.post_ids]
            self.assertEqual(len(post_ids), 20)
            self.assertEqual(len(set(post_ids)), 20)
            self.assertEqual({parse_post_id(value) for value in post_ids}, set(range(1, 21)))

            restarted = AtomicSQLiteFixtureLedger(db_path)
            self.assertEqual(restarted.accepted_story_count("2026-12-07"), 5)
            self.assertEqual(len(restarted.used_fingerprints("2026-12-07")), 5)
            existing = successful[0]
            replay = restarted.reserve_story(existing.operating_date_ist, existing.fingerprint, "retry", 4)
            self.assertEqual(replay.post_ids, existing.post_ids)
            next_day = restarted.reserve_story("2026-12-08", "next-day-fingerprint", "next-day")
            self.assertEqual(next_day.post_ids, ("POST_021", "POST_022", "POST_023", "POST_024"))

    def test_fixture_journal_treats_pre_dispatch_crash_as_uncertain(self):
        with tempfile.TemporaryDirectory() as directory:
            ledger = AtomicSQLiteFixtureLedger(Path(directory) / "fixture.sqlite")
            reservation = ledger.reserve_story("2026-12-07", "fp", "run")
            self.assertFalse(ledger.has_uncertain_mutations("2026-12-07"))
            ledger.transition(reservation, "PRE_DISPATCH", {"intent": "upload"})
            self.assertTrue(ledger.has_uncertain_mutations("2026-12-07"))
            ledger.transition(reservation, "PILOT_READBACK_VERIFIED", {"readback": "exact"})
            self.assertFalse(ledger.has_uncertain_mutations("2026-12-07"))

    def test_local_fixture_ledger_is_not_a_production_backend(self):
        with tempfile.TemporaryDirectory() as directory:
            blockers = AtomicSQLiteFixtureLedger(Path(directory) / "fixture.sqlite").capabilities.production_blockers()
            self.assertIn("ledger is not shared across Cloud tasks", blockers)
            self.assertIn("other Posting Engine writers do not share the ID allocator", blockers)

    def test_post_id_format_switches_from_three_digits_to_four(self):
        self.assertEqual(format_post_id(1), "POST_001")
        self.assertEqual(format_post_id(999), "POST_999")
        self.assertEqual(format_post_id(1000), "POST_1000")
        with self.assertRaises(LedgerError):
            parse_post_id("POST_0001")


class FakeSharedLedger:
    capabilities = LedgerCapabilities(True, True, True, True, True, True, True)

    def __init__(self):
        self.transitions = []
        self.calls = []
        self.reservation = None
        self.lease_allowed = True

    def acquire_writer_lease(self, operating_date_ist, slot, run_id):
        self.calls.append(("lease_acquire", operating_date_ist, slot, run_id))
        return self.lease_allowed

    def release_writer_lease(self, operating_date_ist, slot, run_id):
        self.calls.append(("lease_release", operating_date_ist, slot, run_id))

    def begin_run(self, operating_date_ist, slot, run_id):
        self.calls.append(("begin", operating_date_ist, slot, run_id))

    def has_uncertain_mutations(self, operating_date_ist):
        return False

    def used_fingerprints(self, operating_date_ist):
        return set()

    def accepted_story_count(self, operating_date_ist):
        return 0

    def reserve_story(self, operating_date_ist, fingerprint, run_id, account_count=4):
        self.reservation = StoryReservation(operating_date_ist, fingerprint, run_id, 1, 999,
                                            ("POST_999", "POST_1000", "POST_1001", "POST_1002"))
        self.calls.append(("reserve", fingerprint))
        return self.reservation

    def transition(self, reservation, state, evidence):
        self.transitions.append((state, evidence))


class OrchestratorTests(unittest.TestCase):
    def setUp(self):
        self.tempdir = tempfile.TemporaryDirectory()
        self.root = Path(self.tempdir.name)
        self.now = datetime(2026, 12, 7, 15, 30, tzinfo=timezone.utc).astimezone(
            __import__("zoneinfo").ZoneInfo("Asia/Kolkata"))
        self.item = FeedItem("தமிழ்நாடு பொதுச்சேவை அறிவிப்பு", "https://www.dinamani.com/tamilnadu/service/123",
                             "", "மக்களுக்கு வழங்கப்படும் சேவை குறித்த ஆதார விவரம். " * 15,
                             self.now, "guid-123", "https://www.dinamani.com/stories.rss")
        self.ledger = FakeSharedLedger()
        caps = self.ledger.capabilities
        self.readiness = PilotReadiness("published-v3", True, True, True, True, True, True,
                                        True, True, True, True, True, True, caps)
        self.pe_contract = IsolatedPilotContract("isolated-sheet", "Sheet1", tuple(EXPECTED_HEADERS),
                                                 True, True, "verified no-dispatch test consumer",
                                                 "reel", True, EXPECTED_ACCOUNT_IDS, True,
                                                 "verified direct image fetch contract v1")
        self.rows_written = []
        self.uploads = []

        def render(template, headline, supporting_text):
            self.assertEqual(supporting_text, "")
            path = self.root / f"{template.brand}.png"
            Image.new("RGB", (16, 16), (20, 30, 40)).save(path, format="PNG")
            return path

        def upload(brand, operating_date, fingerprint, image_path, expected_sha256):
            self.assertEqual(hashlib.sha256(Path(image_path).read_bytes()).hexdigest(), expected_sha256)
            asset = SimpleNamespace(file_id=f"drive-{brand}", sha256=expected_sha256)
            self.uploads.append((brand, operating_date, fingerprint))
            return asset

        def append(contract, rows):
            self.assertEqual(contract, self.pe_contract)
            self.rows_written.extend(rows)
            return {"isolated": True}, rows

        template = lambda brand: SimpleNamespace(brand=brand)
        self.services = PilotServices(
            readiness=self.readiness,
            ledger=self.ledger,
            fetch_feed=lambda url: [self.item],
            editorial_decision=lambda item: EditorialDecision(True, "Tamil Nadu", "public_service", "fixture evidence"),
            available_fact_ids=lambda item: {"fact-1"},
            draft_copy=lambda item, facts: EditorialDraft(
                "மாநில சேவை அறிவிப்பு", "", "தகுதியுடைய மக்களுக்கு சேவை வழங்கும் செயல்முறை குறித்து ஆதாரத்தில் கூறப்பட்ட விவரங்கள். "
                "தேதி மற்றும் சூழல் தெளிவாக வழங்கப்பட்டுள்ளன. Source: Dinamani",
                "#தமிழ்நாடு #பொதுசேவை #மக்கள்", ("fact-1",)),
            load_template=template,
            render_headline=render,
            upload_image=upload,
            verified_media_url=lambda asset: f"https://consumer.example/{asset.file_id}.png",
            pe_contract=self.pe_contract,
            append_and_readback=append,
        )

    def tearDown(self):
        self.tempdir.cleanup()

    def test_complete_dependency_injected_pilot_stages_two_assets_and_four_exact_rows(self):
        result = run_nonpublishing_pilot(
            PilotContext("2026-12-07", "T4", "pilot-1", ("https://www.dinamani.com/stories.rss",)),
            self.services, now=self.now)
        self.assertEqual(result["disposition"], "ISOLATED_NONPUBLISHING_PILOT_READBACK_VERIFIED")
        self.assertEqual(result["post_ids"], ["POST_999", "POST_1000", "POST_1001", "POST_1002"])
        self.assertEqual([row[1] for row in self.rows_written], list(EXPECTED_ACCOUNT_IDS))
        self.assertTrue(all(row[5] == "" and row[6] == "reel" and row[7] == row[8] == "" for row in self.rows_written))
        self.assertEqual(len(self.uploads), 2)
        self.assertEqual(result["public_posts"], 0)
        self.assertEqual(result["external_side_effects_verified"], 6)
        self.assertFalse(result["external_mutation_uncertain"])
        self.assertNotIn("append_result", result)
        self.assertEqual(self.ledger.transitions[-1][0], "PILOT_READBACK_VERIFIED")
        self.assertEqual(self.ledger.calls[-1][0], "lease_release")

    def test_partial_second_brand_upload_is_journaled_and_handed_off_as_uncertain(self):
        original_upload = self.services.upload_image

        def fail_second_brand(brand, operating_date, fingerprint, image_path, expected_sha256):
            if brand == "NEW_AREA_EXPRESS":
                raise TimeoutError("provider timeout")
            return original_upload(brand, operating_date, fingerprint, image_path, expected_sha256)

        self.services = replace(self.services, upload_image=fail_second_brand)
        result = run_nonpublishing_pilot(
            PilotContext("2026-12-07", "T4", "partial-upload", ("https://www.dinamani.com/stories.rss",)),
            self.services, now=self.now)
        self.assertEqual(result["disposition"], "UNCERTAIN_DRIVE_STAGE")
        self.assertEqual(result["failed_brand"], "NEW_AREA_EXPRESS")
        self.assertEqual(result["verified_brands"], ["MADURAI_TALK"])
        self.assertEqual(result["external_side_effects_verified"], 1)
        self.assertTrue(result["external_mutation_uncertain"])
        self.assertEqual(self.rows_written, [])
        self.assertEqual(self.ledger.transitions[-1][0], "UNCERTAIN")

    def test_orchestrator_holds_mismatched_pe_readback_and_sanitizes_provider_result(self):
        def mismatched_append(_contract, rows):
            observed = [list(row) for row in rows]
            observed[0][1] = "unexpected-account"
            return {"raw_provider_field": "must not escape"}, observed

        self.services = replace(self.services, append_and_readback=mismatched_append)
        result = run_nonpublishing_pilot(
            PilotContext("2026-12-07", "T4", "bad-readback", ("https://www.dinamani.com/stories.rss",)),
            self.services, now=self.now)
        self.assertEqual(result["disposition"], "UNCERTAIN_PE_READBACK_MISMATCH")
        self.assertEqual(result["readback_rows"], 4)
        self.assertNotIn("raw_provider_field", str(result))
        self.assertEqual(self.ledger.transitions[-1][0], "UNCERTAIN")

    def test_preflight_blocks_before_any_external_operation(self):
        self.services = PilotServices(**{**self.services.__dict__,
            "readiness": PilotReadiness("published-v3", True, True, False, True, False, False,
                                         False, False, False, False, False, False, self.ledger.capabilities)})
        result = run_nonpublishing_pilot(
            PilotContext("2026-12-07", "T1", "blocked", ("https://www.dinamani.com/stories.rss",)),
            self.services, now=self.now)
        self.assertEqual(result["disposition"], "BLOCKED")
        self.assertEqual(result["external_side_effects"], 0)
        self.assertEqual(self.uploads, [])
        self.assertEqual(self.rows_written, [])

    def test_writer_lease_conflict_blocks_before_external_operations(self):
        self.ledger.lease_allowed = False
        result = run_nonpublishing_pilot(
            PilotContext("2026-12-07", "T1", "competing-run", ("https://www.dinamani.com/stories.rss",)),
            self.services, now=self.now)
        self.assertEqual(result["disposition"], "HELD_WRITER_LEASE")
        self.assertEqual(self.uploads, [])
        self.assertEqual(self.rows_written, [])


if __name__ == "__main__":
    unittest.main()
