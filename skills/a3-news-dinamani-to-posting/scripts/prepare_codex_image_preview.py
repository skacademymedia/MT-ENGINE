"""Prepare private PNG previews for Codex visual review without reservations or uploads."""
from __future__ import annotations

import argparse
from datetime import datetime
import hashlib
import json
from pathlib import Path
import re
from zoneinfo import ZoneInfo

from codex_editorial import CodexEditorialArtifact
from copy_builder import validate_copy_candidate
from evaluate_and_deduplicate import select_new, story_fingerprint
from live_provider_factory import create_news_skill_pilot_services
from news_skill_orchestrator import APPROVED_FEED


IST = ZoneInfo("Asia/Kolkata")
RUN_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9._:-]{0,127}\Z")
BRANDS = ("MADURAI_TALK", "NEW_AREA_EXPRESS")


def prepare(artifact_path: Path, output_root: Path, slot: str, run_id: str) -> dict:
    if slot not in {"T1", "T2", "T3", "T4"} or not RUN_ID.fullmatch(run_id):
        raise ValueError("invalid slot or run ID")
    artifact = CodexEditorialArtifact.from_json(artifact_path.read_text(encoding="utf-8"))
    services = create_news_skill_pilot_services(editorial_provider=artifact)
    try:
        now = datetime.now(IST)
        date_ist = now.date().isoformat()
        prior_states = services.ledger.story_states(date_ist)
        if any(state not in {"NEWS_SKILL_ACCEPTED_PE_CONSUMER_PENDING",
                             "RECONCILED_NO_EXTERNAL_EFFECT"} for state in prior_states.values()):
            return {"disposition": "HELD_PENDING_RECONCILIATION", "story_reservations": 0,
                    "uploads": 0, "sheet_rows": 0, "public_posts": 0}
        accepted_count = services.ledger.accepted_story_count(date_ist)
        if accepted_count >= 5:
            return {"disposition": "DAILY_QUOTA_EXHAUSTED", "operating_date_ist": date_ist,
                    "accepted_story_count": accepted_count, "story_reservations": 0,
                    "uploads": 0, "sheet_rows": 0, "public_posts": 0}
        items = services.fetch_feed(APPROVED_FEED)
        candidates = [(item, services.editorial_decision(item)) for item in items]
        selected, rejected = select_new(candidates,
            services.ledger.used_fingerprints(date_ist), accepted_count, now, slot)
        if not selected:
            return {"disposition": "NO_ELIGIBLE_STORY", "operating_date_ist": date_ist,
                    "rejected_count": len(rejected), "story_reservations": 0,
                    "uploads": 0, "sheet_rows": 0, "public_posts": 0}

        target = output_root / run_id
        if target.exists():
            raise ValueError("preview output path already exists")
        target.mkdir(parents=True, exist_ok=False)
        stories = []
        for item in selected:
            fingerprint = story_fingerprint(item)
            body_hash = hashlib.sha256(item.body.encode("utf-8")).hexdigest()
            fact_ids = services.available_fact_ids(item)
            draft = services.draft_copy(item, fact_ids)
            if services.verify_copy_claims(item, draft) is not True:
                raise ValueError("Codex factual review did not match the approved RSS evidence")
            copy = validate_copy_candidate(draft, item.link, item.body, fact_ids)
            story_dir = target / fingerprint
            image_records = {}
            for brand in BRANDS:
                template = services.load_template(brand)
                image_path = services.render_headline(template, copy.headline, story_dir / f"{brand}.png")
                image_hash = hashlib.sha256(image_path.read_bytes()).hexdigest()
                from PIL import Image
                with Image.open(image_path) as image:
                    image.load()
                    dimensions = list(image.size)
                    if image.format != "PNG" or image.size != template.size:
                        raise ValueError("rendered preview differs from the verified square PNG template size")
                image_records[brand] = {
                    "path": str(image_path), "sha256": image_hash, "dimensions": dimensions,
                    "mime_type": "image/png",
                }
            stories.append({
                "story_fingerprint": fingerprint,
                "source_url": item.link,
                "source_body_sha256": body_hash,
                "headline": copy.headline,
                "image_paths": image_records,
            })
        manifest = {
            "schema_version": "a3-news-codex-image-preview-v1",
            "run_id": run_id,
            "slot": slot,
            "operating_date_ist": date_ist,
            "generated_at_ist": now.isoformat(),
            "stories": stories,
            "story_reservations": 0,
            "uploads": 0,
            "sheet_rows": 0,
            "public_posts": 0,
        }
        manifest_path = target / "preview-manifest.json"
        manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, sort_keys=True, indent=2) + "\n",
                                 encoding="utf-8")
        return {"disposition": "PREVIEWS_READY_FOR_CODEX_VISUAL_REVIEW",
                "manifest_path": str(manifest_path), "story_count": len(stories),
                "image_count": sum(len(story["image_paths"]) for story in stories),
                "story_reservations": 0, "uploads": 0, "sheet_rows": 0, "public_posts": 0}
    finally:
        services.cleanup()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--editorial-artifact", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--slot", required=True, choices=("T1", "T2", "T3", "T4"))
    parser.add_argument("--run-id", required=True)
    args = parser.parse_args()
    try:
        print(json.dumps(prepare(args.editorial_artifact, args.output_dir,
                                 args.slot, args.run_id), ensure_ascii=False, indent=2))
        return 0
    except Exception as exc:
        # Never serialize OAuth values, provider error bodies, or raw source text.
        print(json.dumps({"disposition": "FAILED_CLOSED", "reason_class": type(exc).__name__,
                          "story_reservations": 0, "uploads": 0, "sheet_rows": 0,
                          "public_posts": 0}))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
