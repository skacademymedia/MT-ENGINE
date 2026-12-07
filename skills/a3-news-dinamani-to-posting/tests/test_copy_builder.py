import sys
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from copy_builder import CopyError, EditorialDraft, validate_copy_candidate


class CopyBuilderTests(unittest.TestCase):
    def setUp(self):
        self.draft = EditorialDraft("தமிழ் தலைப்பு", "", "மக்களுக்கு தேவையான விரிவான செய்தி. Source: Dinamani", "#மதுரை #தமிழ்நாடு #பொதுசேவை", ("fact-1",))

    def test_candidate_requires_known_internal_evidence_and_tamil(self):
        result = validate_copy_candidate(self.draft, "https://www.dinamani.com/story", "source body", {"fact-1"})
        self.assertEqual(result.disposition, "EDITORIAL_AND_RIGHTS_REVIEW_REQUIRED")
        self.assertEqual(result.fact_ids, ("fact-1",))

    def test_unknown_fact_id_is_rejected(self):
        draft = EditorialDraft(self.draft.headline, self.draft.supporting_text, self.draft.caption,
                               self.draft.hashtags, ("invented-fact",))
        with self.assertRaisesRegex(CopyError, "evidence ID"):
            validate_copy_candidate(draft, "", "source body", {"fact-1"})

    def test_source_url_cannot_enter_public_copy(self):
        draft = EditorialDraft(self.draft.headline, self.draft.supporting_text,
                               self.draft.caption.replace(" Source: Dinamani", " https://www.dinamani.com/story Source: Dinamani"),
                               self.draft.hashtags, ("fact-1",))
        with self.assertRaisesRegex(CopyError, "URL"):
            validate_copy_candidate(draft, "https://www.dinamani.com/story", "body", {"fact-1"})

    def test_long_verbatim_source_span_is_rejected(self):
        body = "இந்த முழு உரை செய்தி ஆதாரத்தில் இருந்து வந்த நீண்ட பகுதியாகும் மற்றும் இதனை அப்படியே வெளியிட முடியாது."
        draft = EditorialDraft("தமிழ் தலைப்பு", "", body + " Source: Dinamani", "#மதுரை #தமிழ்நாடு #பொதுசேவை", ("fact-1",))
        with self.assertRaisesRegex(CopyError, "verbatim"):
            validate_copy_candidate(draft, "", body, {"fact-1"})

    def test_requires_three_distinct_hashtags(self):
        draft = EditorialDraft(self.draft.headline, "", self.draft.caption,
                               "#மதுரை #மதுரை #பொதுசேவை", ("fact-1",))
        with self.assertRaisesRegex(CopyError, "distinct"):
            validate_copy_candidate(draft, "", "feed evidence", {"fact-1"})

    def test_requires_source_acknowledgment_exactly_once_at_caption_end(self):
        draft = EditorialDraft(self.draft.headline, "", self.draft.caption.replace(" Source: Dinamani", ""),
                               self.draft.hashtags, ("fact-1",))
        with self.assertRaisesRegex(CopyError, "Source: Dinamani"):
            validate_copy_candidate(draft, "", "feed evidence", {"fact-1"})

    def test_requires_three_hashtags(self):
        draft = EditorialDraft(self.draft.headline, "", self.draft.caption,
                               "#மதுரை #பொதுசேவை", ("fact-1",))
        with self.assertRaisesRegex(CopyError, "exactly three"):
            validate_copy_candidate(draft, "", "feed evidence", {"fact-1"})

    def test_copy_is_not_marked_ready_even_when_checks_pass(self):
        result = validate_copy_candidate(self.draft, "https://www.dinamani.com/story", "short body", {"fact-1"})
        self.assertNotEqual(result.disposition, "READY")


if __name__ == "__main__":
    unittest.main()
