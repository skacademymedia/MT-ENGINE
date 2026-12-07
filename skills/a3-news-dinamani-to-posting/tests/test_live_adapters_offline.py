import hashlib
import sys
from email.message import Message
from pathlib import Path
import tempfile
import unittest
from urllib.error import HTTPError

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import drive_adapter
from drive_adapter import DriveClient, DriveDestinationContract, DriveError, UncertainDriveMutation
from feed_fetch_and_parse import FeedError, MAX_FEED_BYTES, fetch_feed
from inspect_template import inspect_template
from sheets_adapter import (EXPECTED_ACCOUNT_IDS, EXPECTED_HEADERS, PRODUCTION_SPREADSHEET_ID, IsolatedPilotContract,
                            SheetsClient, SheetsError, UncertainSheetsMutation)


class Response:
    def __init__(self, status=200, data=None, headers=None, chunks=None, url=None):
        self.status_code = status
        self.status = status
        self._data = data or {}
        self.headers = headers or {}
        self._chunks = chunks if chunks is not None else []
        self._url = url

    def json(self):
        return self._data

    def iter_content(self, size):
        yield from self._chunks

    def __enter__(self):
        return self

    def __exit__(self, *_args):
        return False

    def geturl(self):
        return self._url

    def read(self, n=-1):
        data = b"".join(self._chunks)
        return data[:n]

    def close(self):
        return None


class FeedOpener:
    def __init__(self, response=None, error=None):
        self.response, self.error, self.calls = response, error, []

    def open(self, request, timeout):
        self.calls.append(request.full_url)
        if self.error:
            raise self.error
        return self.response


class FeedAdapterTests(unittest.TestCase):
    def test_live_fetch_requires_exact_manifest_url(self):
        opener = FeedOpener()
        with self.assertRaises(FeedError):
            fetch_feed("https://www.dinamani.com/rss/test.xml", set(), opener=opener)
        self.assertEqual(opener.calls, [])

    def test_redirect_is_rejected_without_following(self):
        error = HTTPError("https://www.dinamani.com/rss/test.xml", 302, "redirect", Message(), None)
        opener = FeedOpener(error=error)
        with self.assertRaisesRegex(FeedError, "redirects are not followed"):
            fetch_feed("https://www.dinamani.com/rss/test.xml", {"https://www.dinamani.com/rss/test.xml"}, opener=opener)
        self.assertEqual(len(opener.calls), 1)

    def test_oversized_feed_is_rejected(self):
        headers = Message()
        headers["Content-Type"] = "application/rss+xml"
        body = b"x" * (MAX_FEED_BYTES + 1)
        opener = FeedOpener(Response(data=None, headers=headers, chunks=[body], url="https://www.dinamani.com/rss/test.xml"))
        with self.assertRaisesRegex(FeedError, "5 MB"):
            fetch_feed("https://www.dinamani.com/rss/test.xml", {"https://www.dinamani.com/rss/test.xml"}, opener=opener)

    def test_unexpected_mime_fails_before_parsing(self):
        headers = Message()
        headers["Content-Type"] = "text/html"
        opener = FeedOpener(Response(headers=headers, chunks=[b"<html/>"], url="https://www.dinamani.com/rss/test.xml"))
        with self.assertRaisesRegex(FeedError, "content type"):
            fetch_feed("https://www.dinamani.com/rss/test.xml", {"https://www.dinamani.com/rss/test.xml"}, opener=opener)


class FakeDriveSession:
    def __init__(self, image_bytes, existing=None, readback=None):
        self.image_bytes = image_bytes
        self.existing = existing
        self.readback = readback if readback is not None else image_bytes
        self.posts = 0
        self.file_id = "fake-file-id"
        self.calls = []

    def get(self, url, params=None, timeout=None, stream=False, allow_redirects=True):
        self.calls.append((url, params, allow_redirects))
        if url.endswith("/files"):
            return Response(data={"files": self.existing or []})
        if params and params.get("alt") == "media":
            return Response(chunks=[self.readback])
        file_id = url.rsplit("/", 1)[-1]
        mime = "image/png"
        size = len(self.image_bytes)
        parents = [drive_adapter.IMAGE_FOLDERS["MADURAI_TALK"]]
        return Response(data={"id": file_id, "mimeType": mime, "size": str(size), "parents": parents,
                              "webViewLink": "https://drive.google.com/file/d/fake/view"})

    def post(self, url, params=None, data=None, headers=None, timeout=None, json=None, allow_redirects=True):
        self.posts += 1
        return Response(status=200, data={"id": self.file_id, "name": "fixture.png", "mimeType": "image/png",
                                           "size": str(len(self.image_bytes)),
                                           "parents": [drive_adapter.IMAGE_FOLDERS["MADURAI_TALK"]],
                                           "webViewLink": "https://drive.google.com/file/d/fake/view"})


class DriveAdapterTests(unittest.TestCase):
    def image_fixture(self, directory):
        path = Path(directory) / "fixture.png"
        Image.new("RGB", (32, 32), (20, 30, 40)).save(path)
        data = path.read_bytes()
        return path, data, hashlib.sha256(data).hexdigest()

    def destination(self):
        return DriveDestinationContract("MADURAI_TALK", drive_adapter.IMAGE_FOLDERS["MADURAI_TALK"],
                                        True, "fake isolated-folder evidence")

    def test_template_download_validates_id_hash_mime_and_dimensions(self):
        with tempfile.TemporaryDirectory() as directory:
            path, payload, digest = self.image_fixture(directory)
            previous = drive_adapter.TEMPLATE_MANIFEST["MADURAI_TALK"]
            previous_safe = drive_adapter.SAFE_AREA_MANIFEST["MADURAI_TALK"]
            drive_adapter.TEMPLATE_MANIFEST["MADURAI_TALK"] = {"file_id": "fixture-id", "sha256": digest, "size": (32, 32)}
            drive_adapter.SAFE_AREA_MANIFEST["MADURAI_TALK"] = {
                "safe_box": drive_adapter.Box(1, 1, 31, 31), "protected_boxes": (), "owner_approval": "TEST"
            }
            try:
                client = DriveClient(FakeDriveSession(payload))
                result = client.download_template("MADURAI_TALK", Path(directory) / "downloaded.png")
                self.assertEqual(result.file_id, "fixture-id")
                self.assertEqual(result.sha256, digest)
                self.assertEqual(result.size, (32, 32))
                self.assertEqual(result.safe_box, drive_adapter.Box(1, 1, 31, 31))
            finally:
                drive_adapter.TEMPLATE_MANIFEST["MADURAI_TALK"] = previous
                drive_adapter.SAFE_AREA_MANIFEST["MADURAI_TALK"] = previous_safe

    def test_template_hash_mismatch_fails(self):
        with tempfile.TemporaryDirectory() as directory:
            _path, payload, _digest = self.image_fixture(directory)
            previous = drive_adapter.TEMPLATE_MANIFEST["MADURAI_TALK"]
            drive_adapter.TEMPLATE_MANIFEST["MADURAI_TALK"] = {"file_id": "fixture-id", "sha256": "0" * 64, "size": (32, 32)}
            try:
                with self.assertRaisesRegex(DriveError, "SHA-256"):
                    DriveClient(FakeDriveSession(payload)).download_template("MADURAI_TALK", Path(directory) / "bad.png")
            finally:
                drive_adapter.TEMPLATE_MANIFEST["MADURAI_TALK"] = previous

    def test_template_download_follows_only_bounded_google_redirect_hosts(self):
        with tempfile.TemporaryDirectory() as directory:
            path, payload, digest = self.image_fixture(directory)
            previous = drive_adapter.TEMPLATE_MANIFEST["MADURAI_TALK"]
            previous_safe = drive_adapter.SAFE_AREA_MANIFEST["MADURAI_TALK"]
            drive_adapter.TEMPLATE_MANIFEST["MADURAI_TALK"] = {"file_id": "fixture-id", "sha256": digest, "size": (32, 32)}
            drive_adapter.SAFE_AREA_MANIFEST["MADURAI_TALK"] = {
                "safe_box": drive_adapter.Box(1, 1, 31, 31), "protected_boxes": (), "owner_approval": "TEST"
            }

            class RedirectSession(FakeDriveSession):
                def __init__(self):
                    super().__init__(payload)
                    self.redirects = [
                        Response(status=302, headers={"Location": "https://drive.usercontent.google.com/download?id=fixture-id"}),
                        Response(chunks=[payload]),
                    ]

                def get(self, url, params=None, timeout=None, stream=False, allow_redirects=True):
                    self.calls.append((url, params, allow_redirects))
                    if url.endswith("/files/fixture-id") and params and params.get("fields"):
                        return Response(data={"id": "fixture-id", "mimeType": "image/png", "size": str(len(payload))})
                    return self.redirects.pop(0)

            session = RedirectSession()
            try:
                result = DriveClient(session).download_template("MADURAI_TALK", Path(directory) / "downloaded.png")
                self.assertEqual(result.sha256, digest)
                self.assertEqual(len(session.calls), 3)
                self.assertTrue(all(call[2] is False for call in session.calls))
                self.assertEqual(session.calls[-1][0], "https://drive.usercontent.google.com/download?id=fixture-id")
            finally:
                drive_adapter.TEMPLATE_MANIFEST["MADURAI_TALK"] = previous
                drive_adapter.SAFE_AREA_MANIFEST["MADURAI_TALK"] = previous_safe

    def test_template_download_rejects_redirect_to_unapproved_host(self):
        with tempfile.TemporaryDirectory() as directory:
            path, payload, digest = self.image_fixture(directory)
            previous = drive_adapter.TEMPLATE_MANIFEST["MADURAI_TALK"]
            drive_adapter.TEMPLATE_MANIFEST["MADURAI_TALK"] = {"file_id": "fixture-id", "sha256": digest, "size": (32, 32)}

            class UntrustedRedirectSession(FakeDriveSession):
                def get(self, url, params=None, timeout=None, stream=False, allow_redirects=True):
                    self.calls.append((url, params, allow_redirects))
                    if url.endswith("/files/fixture-id") and params and params.get("fields"):
                        return Response(data={"id": "fixture-id", "mimeType": "image/png", "size": str(len(payload))})
                    return Response(status=302, headers={"Location": "https://example.invalid/file.png"})

            session = UntrustedRedirectSession(payload)
            try:
                with self.assertRaisesRegex(DriveError, "approved HTTPS Google host"):
                    DriveClient(session).download_template("MADURAI_TALK", Path(directory) / "downloaded.png")
                self.assertEqual(len(session.calls), 2)
                self.assertTrue(all(call[2] is False for call in session.calls))
            finally:
                drive_adapter.TEMPLATE_MANIFEST["MADURAI_TALK"] = previous

    def test_template_grid_preview_verifies_hash_without_claiming_a_safe_area(self):
        with tempfile.TemporaryDirectory() as directory:
            path, _payload, digest = self.image_fixture(directory)
            previous = drive_adapter.TEMPLATE_MANIFEST["MADURAI_TALK"]
            drive_adapter.TEMPLATE_MANIFEST["MADURAI_TALK"] = {"file_id": "fixture-id", "sha256": digest, "size": (32, 32)}
            try:
                result = inspect_template("MADURAI_TALK", path, Path(directory) / "grid.png", grid_step=25)
                self.assertEqual(result["sha256"], digest)
                self.assertIsNone(result["safe_area"])
                self.assertTrue((Path(directory) / "grid.png").exists())
            finally:
                drive_adapter.TEMPLATE_MANIFEST["MADURAI_TALK"] = previous

    def test_upload_is_deterministic_readback_verified_and_does_not_share(self):
        with tempfile.TemporaryDirectory() as directory:
            path, payload, digest = self.image_fixture(directory)
            session = FakeDriveSession(payload)
            result = DriveClient(session).upload_png("MADURAI_TALK", "2026-12-05", "a" * 64, path, digest,
                                                     destination=self.destination())
            self.assertEqual(session.posts, 1)
            self.assertEqual(result.sha256, digest)
            self.assertEqual(result.size, len(payload))
            self.assertIsNotNone(result.web_view_link)

    def test_upload_reuses_existing_exact_asset_without_second_create(self):
        with tempfile.TemporaryDirectory() as directory:
            path, payload, digest = self.image_fixture(directory)
            name = f"a3_2026-12-05_{'a'*20}_madurai_talk.png"
            existing = [{"id": "existing-id", "name": name, "mimeType": "image/png", "size": str(len(payload)),
                         "parents": [drive_adapter.IMAGE_FOLDERS["MADURAI_TALK"]]}]
            session = FakeDriveSession(payload, existing=existing)
            result = DriveClient(session).upload_png("MADURAI_TALK", "2026-12-05", "a" * 64, path, digest,
                                                     destination=self.destination())
            self.assertEqual(session.posts, 0)
            self.assertEqual(result.file_id, "existing-id")

    def test_upload_readback_mismatch_holds_uncertain_mutation(self):
        with tempfile.TemporaryDirectory() as directory:
            path, payload, digest = self.image_fixture(directory)
            session = FakeDriveSession(payload, readback=b"different")
            with self.assertRaises(UncertainDriveMutation):
                DriveClient(session).upload_png("MADURAI_TALK", "2026-12-05", "a" * 64, path, digest,
                                                destination=self.destination())

    def test_upload_refuses_unverified_folder_or_missing_evidence(self):
        with tempfile.TemporaryDirectory() as directory:
            path, _payload, digest = self.image_fixture(directory)
            with self.assertRaisesRegex(DriveError, "verified nonpublic Drive destination"):
                DriveClient(FakeDriveSession(path.read_bytes())).upload_png(
                    "MADURAI_TALK", "2026-12-05", "a" * 64, path, digest)

    def test_posting_link_is_not_guessed_from_drive_web_link(self):
        with self.assertRaisesRegex(DriveError, "consumer contract"):
            DriveClient.posting_media_link(None, pe_consumer_verified=False)


class FakeSheetsSession:
    def __init__(self, responses):
        self.responses = list(responses)
        self.posts = 0
        self.gets = 0

    def get(self, *args, **kwargs):
        self.gets += 1
        return self.responses.pop(0)

    def post(self, *args, **kwargs):
        self.posts += 1
        return self.responses.pop(0)


class SheetsAdapterTests(unittest.TestCase):
    def contract(self, spreadsheet_id="isolated-test-id", verified_isolated=True):
        return IsolatedPilotContract(
            spreadsheet_id, "Sheet1", tuple(EXPECTED_HEADERS), verified_isolated,
            True, "verified isolated nonpublishing PE fixture", "reel", True,
            EXPECTED_ACCOUNT_IDS, True, "verified direct consumer image URL v1")

    def rows(self):
        return [
            ["POST_001", "ACC_01", "https://consumer.example/mt.png", "மக்களுக்கு தேவையான உண்மைச் செய்தி. Source: Dinamani", "#மதுரை #தமிழ்நாடு #பொதுசேவை", "", "reel", "", ""],
            ["POST_002", "ACC_02", "https://consumer.example/mt.png", "மக்களுக்கு தேவையான உண்மைச் செய்தி. Source: Dinamani", "#மதுரை #தமிழ்நாடு #பொதுசேவை", "", "reel", "", ""],
            ["POST_003", "ACC_03", "https://consumer.example/nae.png", "மக்களுக்கு தேவையான உண்மைச் செய்தி. Source: Dinamani", "#மதுரை #தமிழ்நாடு #பொதுசேவை", "", "reel", "", ""],
            ["POST_004", "ACC_04", "https://consumer.example/nae.png", "மக்களுக்கு தேவையான உண்மைச் செய்தி. Source: Dinamani", "#மதுரை #தமிழ்நாடு #பொதுசேவை", "", "reel", "", ""],
        ]

    def test_read_registry_validates_actual_metadata_and_headers(self):
        session = FakeSheetsSession([
            Response(data={"spreadsheetId": "sheet-id", "properties": {"title": "MT_CONTENT_REGISTRY"},
                          "sheets": [{"properties": {"sheetId": 1370093261, "title": "Sheet1"}}]}),
            Response(data={"values": [EXPECTED_HEADERS]}),
        ])
        snapshot = SheetsClient(session).read_registry("sheet-id", expected_sheet_id=1370093261)
        self.assertEqual(snapshot.headers, tuple(EXPECTED_HEADERS))
        self.assertEqual(snapshot.row_count, 0)

    def test_production_registry_write_is_rejected_before_network(self):
        session = FakeSheetsSession([])
        contract = self.contract(PRODUCTION_SPREADSHEET_ID)
        with self.assertRaisesRegex(SheetsError, "production registry"):
            SheetsClient(session).append_isolated_group(contract, self.rows())
        self.assertEqual(session.posts, 0)
        self.assertEqual(session.gets, 0)

    def test_pilot_write_fails_without_verified_isolation(self):
        contract = self.contract(verified_isolated=False)
        session = FakeSheetsSession([])
        with self.assertRaisesRegex(SheetsError, "proven isolated nonpublishing"):
            SheetsClient(session).append_isolated_group(contract, self.rows())
        self.assertEqual(session.gets, 0)
        self.assertEqual(session.posts, 0)

    def test_validated_isolated_pilot_append_requires_complete_readback(self):
        contract = self.contract()
        rows = self.rows()
        session = FakeSheetsSession([
            Response(status=200, data={"values": []}),
            Response(status=200, data={"updates": {"updatedRange": "Sheet1!A2:I5"}}),
            Response(status=200, data={"values": rows}),
        ])
        result, observed = SheetsClient(session).append_isolated_group(contract, rows)
        self.assertEqual(result["updates"]["updatedRange"], "Sheet1!A2:I5")
        self.assertEqual(len(observed), 4)

    def test_uncertain_isolated_append_is_not_reported_as_success(self):
        contract = self.contract()
        rows = self.rows()
        session = FakeSheetsSession([
            Response(status=200, data={"values": []}),
            Response(status=200, data={"updates": {"updatedRange": "Sheet1!A2:I5"}}),
            Response(status=200, data={"values": [["wrong"]]}),
        ])
        with self.assertRaises(UncertainSheetsMutation):
            SheetsClient(session).append_isolated_group(contract, rows)

    def test_exact_existing_rows_reconcile_without_second_append(self):
        contract = self.contract()
        rows = self.rows()
        session = FakeSheetsSession([Response(status=200, data={"values": rows})])
        result, observed = SheetsClient(session).append_isolated_group(contract, rows)
        self.assertTrue(result["reconciled"])
        self.assertEqual(observed, rows)
        self.assertEqual(session.posts, 0)

    def test_partial_existing_rows_hold_without_second_append(self):
        contract = self.contract()
        rows = self.rows()
        session = FakeSheetsSession([Response(status=200, data={"values": rows[:2]})])
        with self.assertRaises(UncertainSheetsMutation):
            SheetsClient(session).append_isolated_group(contract, rows)
        self.assertEqual(session.posts, 0)

    def test_pilot_enforces_status_hashtags_and_blank_completion_columns(self):
        contract = self.contract()
        rows = self.rows()
        rows[0][6] = "HOLD"
        with self.assertRaisesRegex(SheetsError, "STATUS=reel"):
            SheetsClient(FakeSheetsSession([])).append_isolated_group(contract, rows)

        rows = self.rows()
        rows[0][7] = "today"
        with self.assertRaisesRegex(SheetsError, "must be blank"):
            SheetsClient(FakeSheetsSession([])).append_isolated_group(contract, rows)


if __name__ == "__main__":
    unittest.main()
