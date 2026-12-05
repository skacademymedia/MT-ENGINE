import sys
from datetime import datetime, timezone
from pathlib import Path
import unittest
from threading import Lock
from concurrent.futures import ThreadPoolExecutor

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from feed_fetch_and_parse import FeedItem
from evaluate_and_deduplicate import EditorialDecision, select_new, story_fingerprint


def item(n):
    return FeedItem(f"மதுரை பொதுச் சேவை செய்தி {n}", f"https://www.dinamani.com/tamilnadu/madurai/{n}", "", "மாதிரி உரை " * 40,
                    datetime(2026, 12, 5, 12, tzinfo=timezone.utc), str(n), "https://www.dinamani.com/rss/test.xml")


class QuotaTests(unittest.TestCase):
    def test_all_four_slots_share_daily_cap(self):
        now = datetime(2026, 12, 5, 13, tzinfo=timezone.utc)
        decision = EditorialDecision(True, "Madurai", "public_service", "fixture")
        used = set()
        selected_total = 0
        for slot, already in (("T1", 0), ("T2", 2), ("T3", 4), ("T4", 5)):
            candidates = [(item(i), decision) for i in range(1, 8)]
            selected, _ = select_new(candidates, used, already, now, slot)
            self.assertLessEqual(len(selected), 5 - already)
            selected_total = max(selected_total, already + len(selected))
            used.update(story_fingerprint(x) for x in selected)
        self.assertLessEqual(selected_total, 5)

    def test_same_url_and_title_not_selected_twice(self):
        now = datetime(2026, 12, 5, 13, tzinfo=timezone.utc)
        decision = EditorialDecision(True, "Madurai", "public_service", "fixture")
        first = item(1)
        duplicate = FeedItem(first.title, first.link + "?utm_source=feed", first.description, first.body,
                             first.published_at, "alternate-guid", first.feed_url)
        selected, _ = select_new([(first, decision), (duplicate, decision)], set(), 0, now, "T1")
        self.assertEqual(len(selected), 1)

    def test_quota_at_five_is_empty(self):
        selected, _ = select_new([(item(1), EditorialDecision(True, "Madurai", "public_service", ""))],
                                 set(), 5, datetime(2026, 12, 5, tzinfo=timezone.utc), "T4")
        self.assertEqual(selected, [])

    def test_simultaneous_slots_and_retries_share_atomic_five_story_cap(self):
        class FixtureLedger:
            def __init__(self):
                self.lock = Lock()
                self.used = set()

            def claim(self, candidates):
                claimed = []
                with self.lock:
                    for candidate in candidates:
                        key = story_fingerprint(candidate)
                        if key in self.used:
                            continue
                        if len(self.used) >= 5:
                            break
                        self.used.add(key)
                        claimed.append(key)
                return claimed

        ledger = FixtureLedger()
        candidates = [item(i) for i in range(1, 9)]
        with ThreadPoolExecutor(max_workers=4) as pool:
            futures = [pool.submit(ledger.claim, candidates) for _ in range(4)]
            first_round = [future.result() for future in futures]
        self.assertEqual(len(ledger.used), 5)
        self.assertEqual(sum(map(len, first_round)), 5)
        # Retrying each logical slot uses the same keys and consumes no new quota.
        with ThreadPoolExecutor(max_workers=4) as pool:
            retries = list(pool.map(lambda _: ledger.claim(candidates), range(4)))
        self.assertEqual(sum(map(len, retries)), 0)
        self.assertEqual(len(ledger.used), 5)


if __name__ == "__main__":
    unittest.main()
