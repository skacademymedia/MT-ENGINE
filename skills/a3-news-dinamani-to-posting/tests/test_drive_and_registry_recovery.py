import sys
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from handoff_gate import ACCOUNTS, Disposition, reconcile, stage_four_rows


class HandoffTests(unittest.TestCase):
    def setUp(self):
        self.rows = stage_four_rows("2026-12-05", "a" * 64,
                                    {"MADURAI_TALK": "https://drive.example/mt.png", "NEW_AREA_EXPRESS": "https://drive.example/nae.png"},
                                    "செயற்கை செய்தி உரை", "#சோதனை")

    def test_exact_four_rows_reuse_brand_asset_for_two_accounts(self):
        self.assertEqual(len(self.rows), 4)
        by_account = {r.account_id: r for r in self.rows}
        self.assertEqual(set(by_account), set(ACCOUNTS))
        self.assertEqual(by_account["ACC_01"].media_link, by_account["ACC_02"].media_link)
        self.assertEqual(by_account["ACC_03"].media_link, by_account["ACC_04"].media_link)
        self.assertNotEqual(by_account["ACC_01"].media_link, by_account["ACC_03"].media_link)

    def test_partial_write_is_held(self):
        expected = {r.post_id_candidate for r in self.rows}
        partial = set(list(expected)[:2])
        self.assertEqual(reconcile(expected, partial), Disposition.HOLD_PARTIAL_OR_UNCERTAIN)

    def test_uncertain_timeout_is_held_even_when_all_rows_seen(self):
        expected = {r.post_id_candidate for r in self.rows}
        self.assertEqual(reconcile(expected, expected, uncertain=True), Disposition.HOLD_PARTIAL_OR_UNCERTAIN)

    def test_complete_readback_reconciles(self):
        expected = {r.post_id_candidate for r in self.rows}
        self.assertEqual(reconcile(expected, expected), Disposition.RECONCILED)


if __name__ == "__main__":
    unittest.main()
