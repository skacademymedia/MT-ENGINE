import os
import json
from datetime import datetime, timezone
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from apps_script_ledger import AppsScriptLedger, AppsScriptLedgerError
from copy_builder import EditorialDraft
from evaluate_and_deduplicate import EditorialDecision, story_fingerprint
from feed_fetch_and_parse import FeedItem
from google_api import GoogleAuthUnavailable, GoogleCredentialBindingError, authorized_session_from_binding
from handoff_gate import provisional_test_sequence
from ledger_contract import (LedgerCapabilities, RECONCILED_NO_EXTERNAL_EFFECT_STATE)
from news_skill_orchestrator import (APPROVED_FEED, NewsSkillPilotContext,
                                     NewsSkillPilotServices,
                                     run_news_skill_nonpublishing_pilot)
from drive_adapter import DriveClient, UploadedAsset
from sheets_adapter import EXPECTED_ACCOUNT_IDS, NewsSkillPilotSheetContract, SheetsClient, SheetsError


class _Response:
    status_code = 200
    def __init__(self, payload): self.payload = payload
    def json(self): return self.payload


class _ScriptSession:
    def __init__(self, result): self.result = result; self.calls = []
    def post(self, url, **kwargs):
        self.calls.append((url, kwargs))
        return _Response({"response": {"result": self.result}})


class OAuthBindingTests(unittest.TestCase):
    def test_client_credentials_alone_are_rejected_without_leaking_secret(self):
        with patch.dict(os.environ, {"A3_NE_CODEX_SHEETS_OAUTH_JSON":
                '{"type":"service_account","private_key":"do-not-print"}'}, clear=True):
            with self.assertRaises(GoogleCredentialBindingError) as raised:
                authorized_session_from_binding("A3_NE_CODEX_SHEETS_OAUTH_JSON",
                    ("https://www.googleapis.com/auth/spreadsheets",))
        self.assertNotIn("do-not-print", str(raised.exception))

    def test_missing_binding_fails_closed(self):
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaisesRegex(GoogleCredentialBindingError, "binding is missing"):
                authorized_session_from_binding("A3_NE_CODEX_DRIVE_OAUTH_JSON",
                    ("https://www.googleapis.com/auth/drive.file",))

    def test_valid_authorized_user_binding_builds_session_without_network(self):
        binding = json.dumps({"type": "authorized_user", "client_id": "unit-test.apps.googleusercontent.com",
            "client_secret": "test-only", "refresh_token": "test-only", "token_uri": "https://oauth2.googleapis.com/token"})
        with patch.dict(os.environ, {"A3_NE_CODEX_DRIVE_OAUTH_JSON": binding}, clear=True):
            try:
                session = authorized_session_from_binding("A3_NE_CODEX_DRIVE_OAUTH_JSON",
                    ("https://www.googleapis.com/auth/drive.file",))
            except GoogleAuthUnavailable:
                self.skipTest("google-auth is installed by the pinned skill environment")
        self.assertEqual(session.credentials.refresh_token, "test-only")
        self.assertEqual(session.credentials.token_uri, "https://oauth2.googleapis.com/token")


class _SheetsResponse:
    def __init__(self, status, payload): self.status_code = status; self.payload = payload
    def json(self): return self.payload


class _SheetsWriteSession:
    def __init__(self, rows): self.rows = rows; self.get_count = 0; self.posted = None
    def get(self, _url, **_kwargs):
        self.get_count += 1
        if self.get_count == 1: return _SheetsResponse(200, {"values": []})
        return _SheetsResponse(200, {"values": self.rows})
    def post(self, _url, **kwargs):
        self.posted = kwargs["json"]["values"]
        return _SheetsResponse(200, {"updates": {"updatedRange": "'Sheet1'!A2:I5"}})


class IsolatedSheetsAdapterTests(unittest.TestCase):
    def _contract(self, spreadsheet_id="pilot-sheet-1"):
        return NewsSkillPilotSheetContract(spreadsheet_id, "Sheet1",
            "A3 NEWS SKILL PILOT - NONPUBLISHING", 1, True, True,
            "OWNER_CONFIRMED_DISCONNECTED_NONPUBLISHING")

    def _rows(self):
        caption = "தமிழில் ஆதாரத்துடன் தயாரிக்கப்பட்ட விரிவான செய்தி. Source: Dinamani"
        hashtags = "#தமிழ்நாடு #அரசு #மக்கள்"
        return [[f"POST_{900001 + n:06d}", account,
            f"https://drive.google.com/uc?export=download&id=brand{n // 2}",
            caption, hashtags, "", "reel", "", ""]
            for n, account in enumerate(EXPECTED_ACCOUNT_IDS)]

    def test_test_sheet_rows_accept_candidate_url_and_verify_exact_a_to_i_readback(self):
        rows = self._rows()
        session = _SheetsWriteSession(rows)
        result, observed = SheetsClient(session).append_news_skill_test_rows(self._contract(), rows)
        self.assertEqual(result["updates"]["updatedRange"], "'Sheet1'!A2:I5")
        self.assertEqual(observed, rows)
        self.assertEqual(session.posted, rows)
        self.assertEqual([len(row) for row in observed], [9, 9, 9, 9])
        self.assertTrue(all(row[5] == row[7] == row[8] == "" and row[6] == "reel" for row in observed))

    def test_production_sheet_is_refused_before_network(self):
        session = _SheetsWriteSession([])
        contract = self._contract("130UarXIOs1UUDbIjBL83HrUCPuVLGWmE_x7igrrEjd4")
        with self.assertRaises(SheetsError):
            SheetsClient(session).append_news_skill_test_rows(contract, self._rows())
        self.assertEqual(session.get_count, 0)


class DriveCandidateUrlTests(unittest.TestCase):
    def test_candidate_url_is_explicitly_a_drive_download_candidate(self):
        asset = UploadedAsset("MADURAI_TALK", "file_123", "pilot.png", "a" * 64, 123, None)
        self.assertEqual(DriveClient.candidate_test_download_url(asset),
                         "https://drive.google.com/uc?export=download&id=file_123")


class AppsScriptLedgerTests(unittest.TestCase):
    def test_execution_api_uses_deployment_id_in_scripts_run_path(self):
        session = _ScriptSession({"ready": True, "schema": "a3-news-skill-ledger-v1",
            "lock": "SCRIPT_LOCK", "timezone": "Asia/Kolkata",
            "spreadsheetId": "isolated-ledger-id", "spreadsheetTitle": "A3 NEWS SKILL LEDGER - PRIVATE daily"})
        ledger = AppsScriptLedger(session, "deployment-id-123")
        ledger.verify_remote()
        self.assertEqual(
            session.calls[0][0],
            "https://script.googleapis.com/v1/scripts/deployment-id-123:run",
        )

    def test_remote_lock_contract_enables_news_quota_but_not_global_ids(self):
        session = _ScriptSession({"ready": True, "schema": "a3-news-skill-ledger-v1",
            "lock": "SCRIPT_LOCK", "timezone": "Asia/Kolkata",
            "spreadsheetId": "isolated-ledger-id", "spreadsheetTitle": "A3 NEWS SKILL LEDGER - PRIVATE daily"})
        ledger = AppsScriptLedger(session, "script-id-1")
        ledger.verify_remote()
        self.assertEqual(ledger.capabilities.news_skill_blockers(), ())
        self.assertTrue(ledger.capabilities.production_blockers())
        self.assertIn(":run", session.calls[0][0])
        self.assertFalse(session.calls[0][1]["json"]["devMode"])

    def test_apps_script_errors_are_redacted(self):
        session = _ScriptSession({})
        session.post = lambda *_args, **_kwargs: _Response({"error": {"message": "secret-token-value"}})
        ledger = AppsScriptLedger(session, "script-id-1")
        with self.assertRaises(AppsScriptLedgerError) as raised:
            ledger.verify_remote()
        self.assertNotIn("secret-token-value", str(raised.exception))

    def test_no_effect_reconciliation_requires_evidence_and_uses_a_new_lease(self):
        fingerprint = "a" * 64
        ledger = AppsScriptLedger(_ScriptSession({}), "deployment-id-123")
        ledger._state = Mock(return_value={"stories": {fingerprint: {"ordinal": 2, "state": "UNCERTAIN_SHEET_READBACK"}}})
        ledger.acquire_writer_lease = Mock(return_value=True)
        ledger.begin_run = Mock()
        ledger.journal = Mock()
        ledger.release_writer_lease = Mock()
        evidence = {"reconciliation_ref": "acceptance-check-1",
            "reconciliation_method": "isolated readback",
            "reconciliation_notes": "No provider writes were made during the isolated test.",
            "provider_effects": "none_verified"}
        result = ledger.reconcile_no_external_effect("2020-01-01", "T2", "reconcile-1", fingerprint, evidence)
        self.assertEqual(result, RECONCILED_NO_EXTERNAL_EFFECT_STATE)
        claim = ledger.journal.call_args.args[0]
        self.assertEqual(claim.story_ordinal, 2)
        self.assertEqual(ledger.journal.call_args.args[2], RECONCILED_NO_EXTERNAL_EFFECT_STATE)
        ledger.release_writer_lease.assert_called_once_with("2020-01-01", "T2", "reconcile-1")

    def test_no_effect_reconciliation_rejects_incomplete_evidence_before_writes(self):
        fingerprint = "b" * 64
        ledger = AppsScriptLedger(_ScriptSession({}), "deployment-id-123")
        ledger._state = Mock(return_value={"stories": {fingerprint: {"ordinal": 1, "state": "UNCERTAIN_UPLOAD"}}})
        ledger.acquire_writer_lease = Mock(return_value=True)
        with self.assertRaisesRegex(AppsScriptLedgerError, "requires a reference"):
            ledger.reconcile_no_external_effect("2020-01-01", "T1", "reconcile-2", fingerprint,
                {"provider_effects": "none_verified"})
        ledger.acquire_writer_lease.assert_not_called()


class _MemoryLedger:
    capabilities = LedgerCapabilities(True, True, False, True, True, False, True)
    def __init__(self): self.states = {}; self.ordinal = 0; self.journal_entries = []
    def acquire_writer_lease(self, _date, _slot, _run): return True
    def release_writer_lease(self, _date, _slot, _run): pass
    def begin_run(self, *_args): pass
    def used_fingerprints(self, _date): return set(self.states)
    def accepted_story_count(self, _date): return len(self.states)
    def story_states(self, _date): return dict(self.states)
    def reserve_news_story(self, date, fingerprint, run_id, _slot, _url, _guid, _body_hash):
        self.ordinal += 1
        self.states[fingerprint] = "RESERVED"
        return type("Claim", (), {"operating_date_ist": date, "fingerprint": fingerprint,
            "run_id": run_id, "story_ordinal": self.ordinal})()
    def journal(self, claim, _slot, state, evidence):
        self.states[claim.fingerprint] = state
        self.journal_entries.append((state, evidence))


class NewsSkillOrchestratorTests(unittest.TestCase):
    def _services(self, append_override=None):
        ledger = _MemoryLedger()
        item = FeedItem("மக்கள் சேவை திட்ட அறிவிப்பு", "https://www.dinamani.com/tamil-nadu/news/2026/12/07/service.html",
            "", "The government announced public-service details supported by this approved RSS text. " * 8,
            datetime(2026, 12, 7, 12, 0, tzinfo=timezone.utc), "dinamani-guid-1", APPROVED_FEED)
        contract = NewsSkillPilotSheetContract("isolated-sheet-1", "Sheet1",
            "A3 NEWS SKILL PILOT - NONPUBLISHING", 1, True, True,
            "OWNER_CONFIRMED_DISCONNECTED_NONPUBLISHING")
        uploaded = []
        def render(_template, _headline, output):
            output.write_bytes(b"rendered-in-test")
            return output
        def upload(brand, _date, fingerprint, _path, digest):
            asset = type("Asset", (), {"file_id": brand + "_file", "sha256": digest})()
            uploaded.append(asset)
            return asset
        def append(_contract, rows):
            if append_override:
                return append_override(rows)
            return {"reconciled": False}, rows
        services = NewsSkillPilotServices(ledger=ledger,
            fetch_feed=lambda _url: [item],
            editorial_decision=lambda _item: EditorialDecision(True, "Chennai", "public_service", "eligible"),
            available_fact_ids=lambda _item: {"fact-1"},
            draft_copy=lambda _item, _facts: EditorialDraft("மக்கள் சேவை அறிவிப்பு", "",
                "அரசு அறிவிப்பில் பொதுமக்களுக்கு தேவையான பல முக்கிய விவரங்கள் தெரிவிக்கப்பட்டுள்ளன. "
                "திட்டத்தின் தகவல்களை குடிமக்கள் அறிந்து பயன்பெறலாம். Source: Dinamani",
                "#சென்னை #தமிழ்நாடு #மக்கள்சேவை", ("fact-1",)),
            verify_copy_claims=lambda _item, _draft: True,
            load_template=lambda brand: type("Template", (), {"brand": brand})(),
            render_headline=render, upload_image=upload,
            candidate_media_url=lambda asset: f"https://drive.google.com/uc?export=download&id={asset.file_id}",
            pilot_sheet=contract, append_and_readback=append)
        return services, ledger, uploaded

    def test_isolated_four_account_handoff_accepts_with_pe_gate_pending(self):
        services, ledger, uploaded = self._services()
        context = NewsSkillPilotContext("2026-12-07", "T3", "pilot-3", (APPROVED_FEED,))
        result = run_news_skill_nonpublishing_pilot(context, services,
            now=datetime(2026, 12, 7, 12, 30, tzinfo=timezone.utc))
        self.assertEqual(result["disposition"], "NEWS_SKILL_PILOT_ACCEPTED__PE_CONSUMER_PENDING")
        self.assertEqual(result["public_posts"], 0)
        self.assertEqual(result["drive_files_staged"], 2)
        self.assertEqual(result["isolated_rows_staged"], 4)
        self.assertEqual(result["accepted_stories"][0]["provisional_post_ids"], [
            f"POST_{provisional_test_sequence('2026-12-07', 1) + offset:03d}" for offset in range(4)])
        self.assertEqual(len(uploaded), 2)
        self.assertIn("NEWS_SKILL_ACCEPTED_PE_CONSUMER_PENDING", ledger.states.values())

    def test_provisional_ids_are_stable_per_date_and_do_not_overlap_days(self):
        first = provisional_test_sequence("2026-12-07", 1)
        second_story = provisional_test_sequence("2026-12-07", 2)
        next_day = provisional_test_sequence("2026-12-08", 1)
        self.assertEqual(second_story, first + 4)
        self.assertGreater(next_day, first + 20)

    def test_incomplete_prior_story_holds_before_second_feed_read(self):
        services, ledger, _uploaded = self._services()
        ledger.states["f" * 64] = "DRIVE_UPLOAD_INTENT"
        calls = []
        services = NewsSkillPilotServices(**{**services.__dict__, "fetch_feed": lambda _url: calls.append(1) or []})
        context = NewsSkillPilotContext("2026-12-07", "T4", "retry-4", (APPROVED_FEED,))
        result = run_news_skill_nonpublishing_pilot(context, services,
            now=datetime(2026, 12, 7, 12, 30, tzinfo=timezone.utc))
        self.assertEqual(result["disposition"], "HELD_PENDING_RECONCILIATION")
        self.assertEqual(calls, [])

    def test_reconciled_no_effect_story_does_not_block_or_repeat(self):
        services, ledger, uploaded = self._services()
        ledger.states["d" * 64] = RECONCILED_NO_EXTERNAL_EFFECT_STATE
        calls = []
        services = NewsSkillPilotServices(**{**services.__dict__,
            "fetch_feed": lambda _url: calls.append(1) or []})
        context = NewsSkillPilotContext("2026-12-07", "T4", "reconciled-4", (APPROVED_FEED,))
        result = run_news_skill_nonpublishing_pilot(context, services,
            now=datetime(2026, 12, 7, 12, 30, tzinfo=timezone.utc))
        self.assertEqual(result["disposition"], "NO_ELIGIBLE_STORY")
        self.assertEqual(calls, [1])
        self.assertEqual(uploaded, [])

    def test_exhausted_daily_quota_returns_specific_status_without_reservation(self):
        services, ledger, uploaded = self._services()
        ledger.states.update({f"{index:064x}": "NEWS_SKILL_ACCEPTED_PE_CONSUMER_PENDING"
                              for index in range(1, 6)})
        context = NewsSkillPilotContext("2026-12-07", "T4", "quota-full", (APPROVED_FEED,))
        result = run_news_skill_nonpublishing_pilot(context, services,
            now=datetime(2026, 12, 7, 12, 30, tzinfo=timezone.utc))
        self.assertEqual(result["disposition"], "DAILY_QUOTA_EXHAUSTED")
        self.assertEqual(len(ledger.states), 5)
        self.assertEqual(uploaded, [])

    def test_failed_visual_review_blocks_before_reservation_and_upload(self):
        services, ledger, uploaded = self._services()
        reviewed = []
        services = NewsSkillPilotServices(**{**services.__dict__,
            "require_image_review": True,
            "image_review_approved": lambda fingerprint, hashes: reviewed.append((fingerprint, hashes)) or False})
        context = NewsSkillPilotContext("2026-12-07", "T3", "image-review-hold", (APPROVED_FEED,))
        result = run_news_skill_nonpublishing_pilot(context, services,
            now=datetime(2026, 12, 7, 12, 30, tzinfo=timezone.utc))
        self.assertEqual(result["disposition"], "CODEX_IMAGE_REVIEW_REQUIRED")
        self.assertEqual(result["story_reservations"], 0)
        self.assertEqual(ledger.states, {})
        self.assertEqual(uploaded, [])
        self.assertEqual(set(reviewed[0][1]), {"MADURAI_TALK", "NEW_AREA_EXPRESS"})

    def test_visual_review_for_exact_rendered_hashes_allows_private_pipeline(self):
        services, ledger, uploaded = self._services()
        services_item = services.fetch_feed(APPROVED_FEED)[0]
        expected_fingerprint = story_fingerprint(services_item)
        services = NewsSkillPilotServices(**{**services.__dict__,
            "require_image_review": True,
            "image_review_approved": lambda fingerprint, hashes:
                fingerprint == expected_fingerprint and
                set(hashes) == {"MADURAI_TALK", "NEW_AREA_EXPRESS"}})
        context = NewsSkillPilotContext("2026-12-07", "T3", "image-review-pass", (APPROVED_FEED,))
        result = run_news_skill_nonpublishing_pilot(context, services,
            now=datetime(2026, 12, 7, 12, 30, tzinfo=timezone.utc))
        self.assertEqual(result["disposition"], "NEWS_SKILL_PILOT_ACCEPTED__PE_CONSUMER_PENDING")
        self.assertEqual(len(uploaded), 2)
        self.assertEqual(len(ledger.states), 1)

    def test_unapproved_feed_is_rejected_before_provider_calls(self):
        services, _ledger, _uploaded = self._services()
        context = NewsSkillPilotContext("2026-12-07", "T1", "bad-feed", ("https://www.dinamani.com/other.rss",))
        result = run_news_skill_nonpublishing_pilot(context, services,
            now=datetime(2026, 12, 7, 7, 30, tzinfo=timezone.utc))
        self.assertEqual(result["disposition"], "BLOCKED")
        self.assertEqual(result["external_side_effects"], 0)


if __name__ == "__main__":
    unittest.main()
