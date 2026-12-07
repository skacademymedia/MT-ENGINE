"""V1.1 runner: offline, live read-only, isolated-pilot preflight, or hard production hold."""
from __future__ import annotations

import argparse
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
import hashlib
import json

from feed_fetch_and_parse import FeedError, fetch_feed, parse_rss
from evaluate_and_deduplicate import story_fingerprint


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", required=True, choices=("DRY_RUN", "LIVE_READ_ONLY", "NONPUBLISHING_PILOT", "AUTHORIZED_PRODUCTION"))
    parser.add_argument("--fixture", type=Path)
    parser.add_argument("--feed-manifest", type=Path)
    parser.add_argument("--feed-url")
    parser.add_argument("--slot", required=True, choices=("T1", "T2", "T3", "T4"))
    parser.add_argument("--run-id", required=True)
    args = parser.parse_args()
    if args.mode == "AUTHORIZED_PRODUCTION":
        print(json.dumps({
            "disposition": "BLOCKED",
            "blockers": ["separate go-live authorization is absent", "public reuse rights are unverified",
                         "shared atomic ledger is not configured", "PE consumer and status=reel image behavior are unverified",
                         "durable scheduled execution binding is unverified"],
            "public_posts": 0,
            "external_side_effects": 0,
        }, ensure_ascii=False, indent=2))
        return 3
    if args.mode == "NONPUBLISHING_PILOT":
        print(json.dumps({
            "disposition": "BLOCKED",
            "blockers": ["no live PilotServices provider is configured in this runtime",
                         "ADC identity is invalid; authenticated Drive/Sheets access is unavailable",
                         "original template bytes and safe areas are not verified",
                         "no proven isolated nonpublishing Drive/PE target is configured",
                         "PE media URL and STATUS=reel image compatibility are unverified",
                         "no approved shared atomic ledger or global sequential ID allocator is connected"],
            "public_posts": 0,
            "external_side_effects": 0,
        }, ensure_ascii=False, indent=2))
        return 5
    if args.fixture is not None and args.feed_manifest is not None:
        parser.error("choose either --fixture or --feed-manifest")
    if args.mode == "LIVE_READ_ONLY" and (args.fixture is not None or args.feed_manifest is None):
        print(json.dumps({"disposition": "BLOCKED", "reason": "LIVE_READ_ONLY requires the verified live feed manifest and cannot use a fixture", "external_side_effects": 0}))
        return 2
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
        fingerprints = sorted(story_fingerprint(item) for item in items)
        result = {
            "disposition": "LIVE_FEED_READ_ONLY_COMPLETE" if args.mode == "LIVE_READ_ONLY" else "LIVE_FEED_PARSE_ONLY",
            "mode": args.mode,
            "run_id": args.run_id,
            "trigger_slot": args.slot,
            "observed_at_ist": datetime.now(ZoneInfo("Asia/Kolkata")).isoformat(),
            "manifest_version": manifest.get("version"),
            "feeds_read": len(feed_urls),
            "items_parsed": len(items),
            "items_with_approved_body": sum(bool(item.body) for item in items),
            "fingerprint_set_sha256": hashlib.sha256("\n".join(fingerprints).encode("ascii")).hexdigest(),
            "external_side_effects": 0,
        }
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    if args.fixture is None:
        print(json.dumps({"disposition": "BLOCKED", "reason": f"{args.mode} requires a fixture or a nonempty verified live feed manifest"}))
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
