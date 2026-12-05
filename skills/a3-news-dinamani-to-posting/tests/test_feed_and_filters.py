import sys
from datetime import datetime, timezone
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from feed_fetch_and_parse import FeedError, parse_rss
from evaluate_and_deduplicate import EditorialDecision, evaluate


FIXTURE = ROOT / "tests/fixtures/dinamani_sample.xml"
FEED = "https://www.dinamani.com/rss/fixture.xml"


class FeedTests(unittest.TestCase):
    def setUp(self):
        self.items = parse_rss(FIXTURE.read_bytes(), FEED)
        self.now = datetime(2026, 12, 5, 13, 0, tzinfo=timezone.utc)
        self.allowed = EditorialDecision(True, "Madurai", "public_service", "fixture only")

    def test_namespaced_encoded_tamil_body(self):
        self.assertEqual(len(self.items), 1)
        self.assertIn("குடிநீர்", self.items[0].body)
        self.assertEqual(self.items[0].published_at.tzinfo, timezone.utc)

    def test_non_dinamani_feed_is_rejected(self):
        with self.assertRaises(FeedError):
            parse_rss(FIXTURE.read_bytes(), "https://example.com/rss.xml")

    def test_missing_encoded_body_fails_closed(self):
        no_body = re.sub(rb"<content:encoded><!\[CDATA\[.*?\]\]></content:encoded>",
                         b"<content:encoded><![CDATA[]]></content:encoded>", FIXTURE.read_bytes(), flags=re.S)
        item = parse_rss(no_body, FEED)[0]
        ok, reason = evaluate(item, self.allowed, self.now)
        self.assertFalse(ok)
        self.assertIn("body is missing", reason)

    def test_future_item_is_rejected(self):
        item = self.items[0]
        future = item.__class__(item.title, item.link, item.description, item.body,
                                datetime(2026, 12, 6, tzinfo=timezone.utc), item.guid, item.feed_url)
        ok, reason = evaluate(future, self.allowed, self.now)
        self.assertFalse(ok)
        self.assertIn("future-dated", reason)

    def test_excluded_editorial_decision_fails(self):
        ok, reason = evaluate(self.items[0], EditorialDecision(False, "Madurai", "crime", "excluded topic"), self.now)
        self.assertFalse(ok)
        self.assertEqual(reason, "excluded topic")


if __name__ == "__main__":
    unittest.main()
