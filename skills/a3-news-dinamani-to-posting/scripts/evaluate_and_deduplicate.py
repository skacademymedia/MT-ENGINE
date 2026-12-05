"""Pure eligibility, topic identity, date window, and five-story quota logic."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
import hashlib
import re
import unicodedata
from urllib.parse import urlsplit, urlunsplit

from feed_fetch_and_parse import FeedItem


MAX_STORIES_PER_IST_DAY = 5
ALLOWED_SLOTS = {"T1", "T2", "T3", "T4"}
@dataclass(frozen=True)
class EditorialDecision:
    eligible: bool
    geography: str
    category: str
    rationale: str


def normalize_url(url: str) -> str:
    parts = urlsplit(url)
    return urlunsplit((parts.scheme.lower(), (parts.hostname or "").lower(), parts.path.rstrip("/"), "", ""))


def normalized_title(title: str) -> str:
    text = unicodedata.normalize("NFKC", title).casefold()
    text = re.sub(r"[^\w\u0B80-\u0BFF]+", " ", text)
    return " ".join(text.split())


def story_fingerprint(item: FeedItem) -> str:
    identity = normalize_url(item.link) + "\n" + normalized_title(item.title)
    return hashlib.sha256(identity.encode("utf-8")).hexdigest()


def evaluate(item: FeedItem, decision: EditorialDecision, now: datetime,
             freshness_hours: int = 24) -> tuple[bool, str]:
    if now.tzinfo is None:
        return False, "clock must be timezone-aware"
    if not item.body:
        return False, "approved content:encoded article body is missing"
    if len(item.body) < 120:
        return False, "feed body is too short to support factual reporting"
    if not decision.eligible:
        return False, decision.rationale or "editorial policy rejected item"
    if decision.geography not in {"Tamil Nadu", "Chennai", "Madurai", "Direct national public impact"}:
        return False, "geography outside approved scope"
    if decision.category not in {"civic", "public_service", "social_welfare", "government", "public_interest_politics"}:
        return False, "category outside approved scope"
    age = now.astimezone(timezone.utc) - item.published_at.astimezone(timezone.utc)
    if age < timedelta(0):
        return False, "future-dated story"
    if age > timedelta(hours=freshness_hours):
        return False, "stale story"
    return True, "eligible"


def select_new(items: list[tuple[FeedItem, EditorialDecision]], existing_fingerprints: set[str],
               already_counted_today: int, now: datetime, slot: str,
               freshness_hours: int = 24) -> tuple[list[FeedItem], list[tuple[str, str]]]:
    if slot not in ALLOWED_SLOTS:
        raise ValueError("trigger_slot must be T1, T2, T3, or T4")
    if not 0 <= already_counted_today <= MAX_STORIES_PER_IST_DAY:
        raise ValueError("daily ledger count is outside the allowed range")
    remaining = MAX_STORIES_PER_IST_DAY - already_counted_today
    selected: list[FeedItem] = []
    rejected: list[tuple[str, str]] = []
    seen = set(existing_fingerprints)
    for item, decision in items:
        fingerprint = story_fingerprint(item)
        if fingerprint in seen:
            rejected.append((item.link, "already consumed or duplicated"))
            continue
        ok, reason = evaluate(item, decision, now, freshness_hours)
        if not ok:
            rejected.append((item.link, reason))
            continue
        if len(selected) >= remaining:
            rejected.append((item.link, "daily unique-story quota exhausted"))
            continue
        selected.append(item)
        seen.add(fingerprint)
    return selected, rejected
