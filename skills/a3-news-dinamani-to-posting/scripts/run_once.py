"""V1.2 skill entrypoint with fail-closed provider loading and redacted run evidence."""
from __future__ import annotations

import argparse
from datetime import datetime
import hashlib
import importlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
from zoneinfo import ZoneInfo

from evaluate_and_deduplicate import story_fingerprint
from feed_fetch_and_parse import FeedError, fetch_feed, parse_rss
from orchestrator import PilotContext, PilotServices, run_nonpublishing_pilot
from news_skill_orchestrator import (APPROVED_FEED, NewsSkillPilotContext,
                                     NewsSkillPilotServices,
                                     run_news_skill_nonpublishing_pilot)


IST = ZoneInfo("Asia/Kolkata")
PRODUCTION_WRITES_ENABLED = False  # Code-controlled release gate; never read from a fixture/environment flag.
RUN_ID_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9._:-]{0,127}\Z")
REPOSITORY_ROOT = Path(__file__).resolve().parents[3]


def _load_pilot_services(spec: str | None, editorial_provider=None,
                         image_review=None) -> PilotServices | NewsSkillPilotServices:
    if not spec:
        raise RuntimeError("no verified nonpublishing provider factory is registered")
    module_name, separator, factory_name = spec.partition(":")
    if not separator or not module_name or not factory_name:
        raise RuntimeError("provider factory must use module.path:callable syntax")
    module = importlib.import_module(module_name)
    factory = getattr(module, factory_name, None)
    if not callable(factory):
        raise RuntimeError("provider factory entrypoint is unavailable")
    if editorial_provider is not None or image_review is not None:
        services = factory(editorial_provider=editorial_provider, image_review=image_review)
    else:
        services = factory()
    if not isinstance(services, (PilotServices, NewsSkillPilotServices)):
        raise RuntimeError("provider factory did not return a supported News Skill pilot services contract")
    if (editorial_provider is not None and isinstance(services, NewsSkillPilotServices) and
            (services.require_image_review is not True or not callable(services.image_review_approved))):
        raise RuntimeError("Codex-native services must require hash-bound visual review before reservation")
    return services


def _atomic_write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    descriptor, temporary_name = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
    temporary = Path(temporary_name)
    try:
        os.fchmod(descriptor, 0o600)
        with os.fdopen(descriptor, "w", encoding="utf-8") as stream:
            stream.write(content)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
    except Exception:
        temporary.unlink(missing_ok=True)
        raise


def _repository_state() -> tuple[str, bool | None]:
    try:
        revision = subprocess.run(["git", "-C", str(REPOSITORY_ROOT), "rev-parse", "HEAD"],
                                  check=True, capture_output=True, text=True, timeout=3).stdout.strip()
        if not re.fullmatch(r"[0-9a-f]{40}", revision):
            return "UNAVAILABLE", None
        status = subprocess.run(["git", "-C", str(REPOSITORY_ROOT), "status", "--porcelain"],
                                check=True, capture_output=True, text=True, timeout=3).stdout
        return revision, not bool(status.strip())
    except (OSError, subprocess.SubprocessError):
        return "UNAVAILABLE", None


def _audit_text(manifest: dict) -> str:
    result = manifest["result"]
    lines = [
        "A3 News Engine V1.3 run audit",
        f"Run ID: {manifest['run_id']}",
        f"Mode: {manifest['mode']}",
        f"Started (IST): {manifest['started_at_ist']}",
        f"Finished (IST): {manifest['finished_at_ist']}",
        f"Disposition: {result.get('disposition', 'UNKNOWN')}",
        f"Public posts: {result.get('public_posts', 0)}",
        f"Verified external side effects: {result.get('external_side_effects_verified', result.get('external_side_effects', 0))}",
        f"Uncertain mutation: {bool(result.get('external_mutation_uncertain', False))}",
        f"Items missing approved RSS body: {result.get('items_missing_approved_body', 0)}",
    ]
    blockers = result.get("blockers")
    if isinstance(blockers, list):
        lines.append("Blockers:")
        lines.extend(f"- {item}" for item in blockers)
    reason = result.get("reason")
    if isinstance(reason, str):
        lines.append(f"Reason: {reason}")
    return "\n".join(lines) + "\n"


def _emit(args, mode: str, started: datetime, result: dict) -> None:
    finished = datetime.now(IST)
    code_revision, working_tree_clean = _repository_state()
    manifest = {
        "schema_version": "a3-ne-run-manifest-v1",
        "mode": mode,
        "run_id": args.run_id,
        "trigger_slot": args.slot,
        "started_at_ist": started.astimezone(IST).isoformat(),
        "finished_at_ist": finished.isoformat(),
        "code_revision": code_revision,
        "working_tree_clean": working_tree_clean,
        "result": result,
    }
    encoded = json.dumps(manifest, ensure_ascii=False, sort_keys=True, indent=2) + "\n"
    try:
        if args.manifest_out:
            _atomic_write(args.manifest_out, encoded)
        if args.audit_out:
            _atomic_write(args.audit_out, _audit_text(manifest))
    except OSError:
        # Never print paths or exception text that might contain deployment details.
        manifest["evidence_write_error"] = "OSError"
        encoded = json.dumps(manifest, ensure_ascii=False, sort_keys=True, indent=2) + "\n"
    print(encoded, end="")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", required=True, choices=("DRY_RUN", "LIVE_READ_ONLY", "NONPUBLISHING_PILOT", "AUTHORIZED_PRODUCTION"))
    parser.add_argument("--fixture", type=Path)
    parser.add_argument("--feed-manifest", type=Path)
    parser.add_argument("--feed-url")
    parser.add_argument("--slot", required=True, choices=("T1", "T2", "T3", "T4"))
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--services-factory", help="trusted installed Python provider as module.path:factory (pilot mode only)")
    parser.add_argument("--codex-editorial-artifact",
                        help="Codex-reviewed JSON artifact path, or '-' to read the artifact from stdin")
    parser.add_argument("--codex-image-review", type=Path,
                        help="Codex visual-review JSON bound to both rendered image hashes")
    parser.add_argument("--manifest-out", type=Path, help="write a redacted machine-readable run manifest")
    parser.add_argument("--audit-out", type=Path, help="write a redacted human-readable audit report")
    args = parser.parse_args()
    started = datetime.now(IST)
    if not RUN_ID_RE.fullmatch(args.run_id):
        result = {"disposition": "BLOCKED", "reason": "run ID is not a stable safe identifier", "external_side_effects": 0}
        _emit(args, args.mode, started, result)
        return 2

    if ((args.codex_editorial_artifact or args.codex_image_review) and
            args.mode != "NONPUBLISHING_PILOT"):
        result = {"disposition": "BLOCKED",
                  "reason": "Codex editorial artifacts are accepted only by NONPUBLISHING_PILOT",
                  "public_posts": 0, "external_side_effects": 0}
        _emit(args, args.mode, started, result)
        return 2

    if args.mode == "AUTHORIZED_PRODUCTION":
        gate_blocker = ("production writes are disabled by the code-controlled release gate"
                        if not PRODUCTION_WRITES_ENABLED else
                        "production adapters and verified production authorization are not installed")
        result = {
            "disposition": "BLOCKED",
            "blockers": [gate_blocker,
                         "separate owner go-live authorization is absent",
                         "source reuse rights, shared atomic ledger, PE consumer and schedule binding are not fully accepted"],
            "public_posts": 0,
            "external_side_effects": 0,
        }
        _emit(args, args.mode, started, result)
        return 3

    if args.fixture is not None and args.feed_manifest is not None:
        result = {"disposition": "BLOCKED", "reason": "choose either --fixture or --feed-manifest", "external_side_effects": 0}
        _emit(args, args.mode, started, result)
        return 2

    if args.mode == "NONPUBLISHING_PILOT":
        if args.fixture is not None or args.feed_manifest is None:
            result = {"disposition": "BLOCKED", "reason": "pilot mode requires the verified live feed manifest", "external_side_effects": 0}
            _emit(args, args.mode, started, result)
            return 5
        try:
            manifest_data = json.loads(args.feed_manifest.read_text(encoding="utf-8"))
            feed_urls = manifest_data.get("feed_urls", [])
            if not isinstance(feed_urls, list) or not feed_urls or any(not isinstance(url, str) for url in feed_urls):
                raise ValueError("manifest must contain a nonempty list of feed URLs")
            if len(set(feed_urls)) != len(feed_urls):
                raise ValueError("feed manifest contains duplicate URLs")
            if feed_urls != [APPROVED_FEED]:
                raise ValueError("V1.3 pilot requires only the official Dinamani stories.rss feed")
            editorial_provider = None
            image_review = None
            if args.codex_editorial_artifact:
                from codex_editorial import CodexEditorialArtifact, MAX_ARTIFACT_BYTES
                if args.codex_editorial_artifact == "-":
                    encoded = sys.stdin.read(MAX_ARTIFACT_BYTES + 1)
                else:
                    encoded = args.codex_editorial_artifact
                    if Path(encoded).stat().st_size > MAX_ARTIFACT_BYTES:
                        raise ValueError("Codex editorial artifact is too large")
                    encoded = Path(encoded).read_text(encoding="utf-8")
                editorial_provider = CodexEditorialArtifact.from_json(encoded)
            if args.codex_image_review:
                if editorial_provider is None:
                    raise ValueError("Codex image review requires a Codex editorial artifact")
                from codex_image_review import CodexImageReview, MAX_REVIEW_BYTES
                if args.codex_image_review.stat().st_size > MAX_REVIEW_BYTES:
                    raise ValueError("Codex image review is too large")
                image_review = CodexImageReview.from_json(
                    args.codex_image_review.read_text(encoding="utf-8"))
            services = _load_pilot_services(args.services_factory, editorial_provider, image_review)
        except Exception as exc:
            # Error class only: provider or credential exceptions can contain secret material.
            result = {"disposition": "BLOCKED", "reason_class": type(exc).__name__,
                      "blockers": ["a valid live provider factory and verified service contracts are required"],
                      "public_posts": 0, "external_side_effects": 0}
            _emit(args, args.mode, started, result)
            return 5
        context = PilotContext(started.astimezone(IST).date().isoformat(), args.slot, args.run_id, tuple(feed_urls))
        try:
            if isinstance(services, NewsSkillPilotServices):
                news_context = NewsSkillPilotContext(context.operating_date_ist, args.slot,
                                                     args.run_id, tuple(feed_urls))
                result = run_news_skill_nonpublishing_pilot(news_context, services, now=started)
            else:
                result = run_nonpublishing_pilot(context, services, now=started)
        except Exception as exc:
            result = {"disposition": "FAILED_CLOSED", "reason_class": type(exc).__name__,
                      "public_posts": 0, "external_mutation_uncertain": True}
            _emit(args, args.mode, started, result)
            return 6
        if args.codex_editorial_artifact:
            result["editorial_provider_mode"] = "CODEX_NATIVE_STRUCTURED_ARTIFACT"
            result["external_llm_required"] = False
            result["image_review_mode"] = "CODEX_SHA256_BOUND_REQUIRED"
        _emit(args, args.mode, started, result)
        if result.get("disposition", "").startswith("UNCERTAIN"):
            return 6
        return 0 if result.get("disposition") in {
            "ISOLATED_NONPUBLISHING_PILOT_READBACK_VERIFIED",
            "NEWS_SKILL_PILOT_ACCEPTED__PE_CONSUMER_PENDING",
            "DAILY_QUOTA_EXHAUSTED",
            "NO_ELIGIBLE_STORY",
        } else 5

    if args.services_factory:
        result = {"disposition": "BLOCKED", "reason": "provider factories are accepted only in NONPUBLISHING_PILOT mode", "external_side_effects": 0}
        _emit(args, args.mode, started, result)
        return 2
    if args.mode == "LIVE_READ_ONLY" and (args.fixture is not None or args.feed_manifest is None):
        result = {"disposition": "BLOCKED", "reason": "LIVE_READ_ONLY requires the verified live feed manifest and cannot use a fixture", "external_side_effects": 0}
        _emit(args, args.mode, started, result)
        return 2

    if args.fixture is None and args.feed_manifest is not None:
        try:
            manifest_data = json.loads(args.feed_manifest.read_text(encoding="utf-8"))
        except (OSError, ValueError, json.JSONDecodeError) as exc:
            result = {"disposition": "FEED_READ_FAILED", "reason_class": type(exc).__name__, "external_side_effects": 0}
            _emit(args, args.mode, started, result)
            return 4
        feed_urls = manifest_data.get("feed_urls", []) if isinstance(manifest_data, dict) else []
        if not isinstance(feed_urls, list) or not feed_urls:
            result = {"disposition": "BLOCKED", "reason": "no owner-approved Dinamani feed URLs are configured", "external_side_effects": 0}
            _emit(args, args.mode, started, result)
            return 2
        if any(not isinstance(url, str) for url in feed_urls) or len(set(feed_urls)) != len(feed_urls):
            result = {"disposition": "BLOCKED", "reason": "feed manifest must contain unique URL strings", "external_side_effects": 0}
            _emit(args, args.mode, started, result)
            return 2
        try:
            items = [item for url in feed_urls for item in fetch_feed(url, set(feed_urls))]
        except (FeedError, OSError) as exc:
            result = {"disposition": "FEED_READ_FAILED", "reason_class": type(exc).__name__, "external_side_effects": 0}
            _emit(args, args.mode, started, result)
            return 4
        fingerprints = sorted(story_fingerprint(item) for item in items)
        items_with_body = sum(bool(item.body) for item in items)
        items_without_body = len(items) - items_with_body
        result = {
            "disposition": ("LIVE_FEED_READ_ONLY_COMPLETE" if args.mode == "LIVE_READ_ONLY" else "LIVE_FEED_PARSE_ONLY")
                           if items_without_body == 0 else "LIVE_FEED_READ_ONLY_WITH_REJECTED_ITEMS",
            "mode": args.mode,
            "run_id": args.run_id,
            "trigger_slot": args.slot,
            "observed_at_ist": datetime.now(IST).isoformat(),
            "manifest_version": manifest_data.get("version"),
            "feeds_read": len(feed_urls),
            "items_parsed": len(items),
            "items_with_approved_body": items_with_body,
            "items_missing_approved_body": items_without_body,
            "feed_content_integrity": "ALL_ITEMS_HAVE_APPROVED_BODY" if items_without_body == 0 else "ONE_OR_MORE_ITEMS_REJECTED",
            "fingerprint_set_sha256": hashlib.sha256("\n".join(fingerprints).encode("ascii")).hexdigest(),
            "external_side_effects": 0,
        }
        _emit(args, args.mode, started, result)
        return 0

    if args.fixture is None:
        result = {"disposition": "BLOCKED", "reason": f"{args.mode} requires a fixture or a nonempty verified live feed manifest", "external_side_effects": 0}
        _emit(args, args.mode, started, result)
        return 2
    raw = args.fixture.read_bytes()
    feed_url = args.feed_url or "https://www.dinamani.com/rss/fixture.xml"
    items = parse_rss(raw, feed_url)
    result = {
        "disposition": "OFFLINE_FIXTURE_PARSED",
        "mode": args.mode,
        "run_id": args.run_id,
        "trigger_slot": args.slot,
        "observed_at_ist": datetime.now(IST).isoformat(),
        "fixture_sha256": hashlib.sha256(raw).hexdigest(),
        "items_parsed": len(items),
        "items_with_approved_body": sum(bool(item.body) for item in items),
        "external_side_effects": 0,
    }
    _emit(args, args.mode, started, result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
