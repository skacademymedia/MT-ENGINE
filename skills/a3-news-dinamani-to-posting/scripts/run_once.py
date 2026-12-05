"""Offline-safe runner. Production integrations remain unavailable and fail closed."""
from __future__ import annotations

import argparse
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
import hashlib
import json

from feed_fetch_and_parse import FeedError, fetch_feed, parse_rss


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", required=True, choices=("DRY_RUN", "AUTHORIZED_PRODUCTION"))
    parser.add_argument("--fixture", type=Path)
    parser.add_argument("--feed-manifest", type=Path)
    parser.add_argument("--feed-url")
    parser.add_argument("--slot", required=True, choices=("T1", "T2", "T3", "T4"))
    parser.add_argument("--run-id", required=True)
    args = parser.parse_args()
    if args.mode == "AUTHORIZED_PRODUCTION":
        print(json.dumps({"disposition": "BLOCKED", "reason": "production connectors, verified contracts, rights, durable shared ledger, and cloud scheduler are not configured"}))
        return 3
    if args.fixture is not None and args.feed_manifest is not None:
        parser.error("choose either --fixture or --feed-manifest")
    if args.fixture is None and args.feed_manifest is not None:
        manifest = json.loads(args.feed_manifest.read_text(encoding="utf-8"))
        feed_urls = manifest.get("feed_urls", [])
        if not feed_urls:
            print(json.dumps({"disposition": "BLOCKED", "reason": "no owner-approved Dinamani feed URLs are configured"}))
            return 2
        if not isinstance(feed_urls, list) or any(not isinstance(url, str) for url in feed_urls):
            print(json.dumps({"disposition": "BLOCKED", "reason": "feed manifest must contain a list of URL strings"}))
            return 2
        if len(set(feed_urls)) != len(feed_urls):
            print(json.dumps({"disposition": "BLOCKED", "reason": "feed manifest contains duplicate or invalid entries"}))
            return 2
        try:
            items = [item for url in feed_urls for item in fetch_feed(url, set(feed_urls))]
        except (FeedError, OSError) as exc:
            print(json.dumps({"disposition": "FEED_READ_FAILED", "reason": str(exc), "external_side_effects": 0}))
            return 4
        result = {
            "disposition": "LIVE_FEED_PARSE_ONLY",
            "mode": args.mode,
            "run_id": args.run_id,
            "trigger_slot": args.slot,
            "observed_at_ist": datetime.now(ZoneInfo("Asia/Kolkata")).isoformat(),
            "feeds_read": len(feed_urls),
            "items_parsed": len(items),
            "items_with_approved_body": sum(bool(item.body) for item in items),
            "external_side_effects": 0,
        }
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    if args.fixture is None:
        print(json.dumps({"disposition": "BLOCKED", "reason": "DRY_RUN requires a fixture or a nonempty owner-approved live feed manifest"}))
        return 2
    raw = args.fixture.read_bytes()
    feed_url = args.feed_url or "https://www.dinamani.com/rss/fixture.xml"
    items = parse_rss(raw, feed_url)
    now = datetime.now(ZoneInfo("Asia/Kolkata"))
    result = {
        "disposition": "OFFLINE_FIXTURE_PARSED",
        "mode": args.mode,
        "run_id": args.run_id,
        "trigger_slot": args.slot,
        "observed_at_ist": now.isoformat(),
        "fixture_sha256": hashlib.sha256(raw).hexdigest(),
        "items_parsed": len(items),
        "items_with_approved_body": sum(bool(item.body) for item in items),
        "external_side_effects": 0,
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
