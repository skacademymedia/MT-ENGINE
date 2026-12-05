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
from drive_adapter import DriveClient, DriveError, UncertainDriveMutation
from feed_fetch_and_parse import FeedError, MAX_FEED_BYTES, fetch_feed
from inspect_template import inspect_template
from sheets_adapter import (EXPECTED_HEADERS, PRODUCTION_SPREADSHEET_ID, IsolatedPilotContract,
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

    def get(self, url, params=None, timeout=None, stream=False):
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

    def post(self, url, params=None, data=None, headers=None, timeout=None, json=None):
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

    def test_template_download_validates_id_hash_mime_and_dimensions(self):
        with tempfile.TemporaryDirectory() as directory:
            path, payload, digest = self.image_fixture(directory)
            previous = drive_adapter.TEMPLATE_MANIFEST["MADURAI_TALK"]
            drive_adapter.TEMPLATE_MANIFEST["MADURAI_TALK"] = {"file_id": "fixture-id", "sha256": digest, "size": (32, 32)}
            try:
                client = DriveClient(FakeDriveSession(payload))
                result = client.download_template("MADURAI_TALK", Path(directory) / "downloaded.png")
                self.assertEqual(result.file_id, "fixture-id")
                self.assertEqual(result.sha256, digest)
                self.assertEqual(result.size, (32, 32))
            finally:
                drive_adapter.TEMPLATE_MANIFEST["MADURAI_TALK"] = previous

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
            result = DriveClient(session).upload_png("MADURAI_TALK", "2026-12-05", "a" * 64, path, digest)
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
            result = DriveClient(session).upload_png("MADURAI_TALK", "2026-12-05", "a" * 64, path, digest)
            self.assertEqual(session.posts, 0)
            self.assertEqual(result.file_id, "existing-id")

    def test_upload_readback_mismatch_holds_uncertain_mutation(self):
        with tempfile.TemporaryDirectory() as directory:
            path, payload, digest = self.image_fixture(directory)
            session = FakeDriveSession(payload, readback=b"different")
            with self.assertRaises(UncertainDriveMutation):
                DriveClient(session).upload_png("MADURAI_TALK", "2026-12-05", "a" * 64, path, digest)

    def test_posting_link_is_not_guessed_from_drive_web_link(self):
        with self.assertRaisesRegex(DriveError, "consumer contract"):
            DriveClient.posting_media_link(None, pe_consumer_verified=False)


class FakeSheetsSession:
    def __init__(self, responses):
        self.responses = list(responses)
        self.posts = 0

    def get(self, *args, **kwargs):
        return self.responses.pop(0)

    def post(self, *args, **kwargs):
        self.posts += 1
        return self.responses.pop(0)


class SheetsAdapterTests(unittest.TestCase):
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
        contract = IsolatedPilotContract(PRODUCTION_SPREADSHEET_ID, "Sheet1", tuple(EXPECTED_HEADERS), True,
                                         "HOLD", ("ACC_01", "ACC_02", "ACC_03", "ACC_04"), "POST-[A-Z0-9]+", "contract-url")
        with self.assertRaisesRegex(SheetsError, "production registry"):
            SheetsClient(session).append_isolated_group(contract, [])
        self.assertEqual(session.posts, 0)

    def test_pilot_write_fails_without_verified_isolation(self):
        contract = IsolatedPilotContract("isolated-test-id", "Sheet1", tuple(EXPECTED_HEADERS), False,
                                         "HOLD", ("ACC_01", "ACC_02", "ACC_03", "ACC_04"), "POST-[A-Z0-9]+", "contract-url")
        with self.assertRaisesRegex(SheetsError, "isolated nonpublishing"):
            SheetsClient(FakeSheetsSession([])).append_isolated_group(contract, [])

    def test_validated_isolated_pilot_append_requires_complete_readback(self):
        account_ids = ("ACC_01", "ACC_02", "ACC_03", "ACC_04")
        contract = IsolatedPilotContract("isolated-test-id", "Sheet1", tuple(EXPECTED_HEADERS), True,
                                         "HOLD", account_ids, r"POST-[A-Z0-9]+", "verified-media-contract")
        rows = [[f"POST-{i}", account_ids[i - 1], "media", "caption", "#tag", "", "HOLD", "", ""]
                for i in range(1, 5)]
        session = FakeSheetsSession([
            Response(status=200, data={"updates": {"updatedRange": "Sheet1!A2:I5"}}),
            Response(status=200, data={"values": [row[:7] for row in rows]}),
        ])
        result, observed = SheetsClient(session).append_isolated_group(contract, rows)
        self.assertEqual(result["updates"]["updatedRange"], "Sheet1!A2:I5")
        self.assertEqual(len(observed), 4)

    def test_uncertain_isolated_append_is_not_reported_as_success(self):
        account_ids = ("ACC_01", "ACC_02", "ACC_03", "ACC_04")
        contract = IsolatedPilotContract("isolated-test-id", "Sheet1", tuple(EXPECTED_HEADERS), True,
                                         "HOLD", account_ids, r"POST-[A-Z0-9]+", "verified-media-contract")
        rows = [[f"POST-{i}", account_ids[i - 1], "media", "caption", "#tag", "", "HOLD", "", ""]
                for i in range(1, 5)]
        session = FakeSheetsSession([
            Response(status=200, data={"updates": {"updatedRange": "Sheet1!A2:I5"}}),
            Response(status=200, data={"values": [["wrong"]]}),
        ])
        with self.assertRaises(UncertainSheetsMutation):
            SheetsClient(session).append_isolated_group(contract, rows)


if __name__ == "__main__":
    unittest.main()
