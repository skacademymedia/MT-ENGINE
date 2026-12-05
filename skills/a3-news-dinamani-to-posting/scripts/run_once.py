"""Offline-safe runner. Production integrations remain unavailable and fail closed."""
from __future__ import annotations

import argparse
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
import hashlib
import json

from feed_fetch_and_parse import parse_rss


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", required=True, choices=("DRY_RUN", "AUTHORIZED_PRODUCTION"))
    parser.add_argument("--fixture", type=Path)
    parser.add_argument("--feed-url")
    parser.add_argument("--slot", required=True, choices=("T1", "T2", "T3", "T4"))
    parser.add_argument("--run-id", required=True)
    args = parser.parse_args()
    if args.mode == "AUTHORIZED_PRODUCTION":
        print(json.dumps({"disposition": "BLOCKED", "reason": "production connectors, verified contracts, rights, durable shared ledger, and cloud scheduler are not configured"}))
        return 3
    if args.fixture is None:
        print(json.dumps({"disposition": "BLOCKED", "reason": "DRY_RUN requires a local fixture; live feeds are not enabled in the runner"}))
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
