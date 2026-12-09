"""Fail-closed Google-backed provider factory for an isolated News Skill pilot.

The ChatGPT editorial provider is injected through an approved runtime module;
this factory never substitutes canned copy or an undocumented model endpoint.
"""
from __future__ import annotations

from dataclasses import dataclass
import importlib
import os
from pathlib import Path
import subprocess
import tempfile

from apps_script_ledger import AppsScriptLedger
from compose_brand_image import render
from drive_adapter import (IMAGE_FOLDERS, SAFE_AREA_MANIFEST, TEMPLATE_MANIFEST,
                           DriveClient, DriveDestinationContract)
from evaluate_and_deduplicate import EditorialDecision
from feed_fetch_and_parse import fetch_feed
from google_api import GoogleCredentialBindingError
from news_skill_orchestrator import (APPROVED_FEED, NewsSkillPilotServices)
from sheets_adapter import (EXPECTED_ACCOUNT_IDS, PRODUCTION_SPREADSHEET_ID,
                            NewsSkillPilotSheetContract, SheetsClient)


TEMPLATE_LIBRARY_SPREADSHEET_ID = "10ex_QjprNr8Gq3_3TUk8qZxAVaYahXwQW1SAuySNSfA"
TEMPLATE_LIBRARY_TAB = "TEMPLATE_LIBRARY"
PRODUCTION_SHEET_TAB = "Sheet1"
PRODUCTION_SHEET_ID = 1370093261
BRANDS = ("MADURAI_TALK", "NEW_AREA_EXPRESS")


class LiveProviderConfigurationError(RuntimeError):
    pass


@dataclass(frozen=True)
class RenderTemplate:
    brand: str
    path: Path
    sha256: str
    size: tuple[int, int]
    safe_box: object
    protected_boxes: tuple[object, ...]
    tamil_font: Path


def _required(name: str) -> str:
    value = os.environ.get(name, "").strip()
    if not value:
        raise LiveProviderConfigurationError(f"Required secure runtime binding is missing: {name}")
    return value


def _load_copy_provider(editorial_provider=None):
    """Prefer active Codex output; keep the legacy provider as an optional fallback.

    The Codex-native path supplies an already-reviewed, source-bound artifact
    from the agent context. It never imports or calls a second language model.
    """
    if editorial_provider is not None:
        provider = editorial_provider
    else:
        spec = _required("A3_NE_COPY_PROVIDER")
        module_name, separator, factory_name = spec.partition(":")
        if not separator or not module_name or not factory_name:
            raise LiveProviderConfigurationError("A3_NE_COPY_PROVIDER must name a trusted module and factory")
        module = importlib.import_module(module_name)
        factory = getattr(module, factory_name, None)
        if not callable(factory):
            raise LiveProviderConfigurationError("Configured editorial provider factory is not callable")
        provider = factory()
    for method in ("editorial_decision", "available_fact_ids", "draft_copy", "verify_copy_claims"):
        if not callable(getattr(provider, method, None)):
            raise LiveProviderConfigurationError("Editorial provider is missing a required News Skill method")
    return provider


def _tamil_font() -> Path:
    configured = os.environ.get("A3_NE_TAMIL_FONT_PATH")
    candidate = Path(configured) if configured else None
    if candidate is None:
        try:
            result = subprocess.run(["fc-match", "-f", "%{file}", "Noto Sans Tamil"],
                                    check=True, capture_output=True, text=True, timeout=5)
            candidate = Path(result.stdout.strip())
        except (OSError, subprocess.SubprocessError):
            candidate = None
    if candidate is None or not candidate.is_file():
        raise LiveProviderConfigurationError("A3_NE_TAMIL_FONT_PATH must bind a readable Tamil font")
    try:
        from PIL import features
    except ImportError as exc:
        raise LiveProviderConfigurationError("Pillow is unavailable") from exc
    if not features.check("raqm"):
        raise LiveProviderConfigurationError("Pillow RAQM/HarfBuzz/FriBidi rendering support is required")
    return candidate


def create_news_skill_pilot_services(editorial_provider=None, image_review=None) -> NewsSkillPilotServices:
    """Verify live bindings before returning any service capable of mutations."""
    if os.environ.get("A3_NE_APPROVED_FEED", APPROVED_FEED) != APPROVED_FEED:
        raise LiveProviderConfigurationError("Only the official Dinamani stories.rss feed is allowed")
    try:
        drive = DriveClient.from_authorized_user_binding("A3_NE_CODEX_DRIVE_OAUTH_JSON")
        sheets = SheetsClient.from_authorized_user_binding("A3_NE_CODEX_SHEETS_OAUTH_JSON", write=True)
    except GoogleCredentialBindingError:
        raise

    # Read-only authenticated access checks for the exact owner-supplied
    # template workbook and downstream Posting Engine workbook.
    sheets.verify_template_library_membership(TEMPLATE_LIBRARY_SPREADSHEET_ID,
        TEMPLATE_LIBRARY_TAB, {entry["file_id"] for entry in TEMPLATE_MANIFEST.values()})
    production_snapshot = sheets.read_registry(PRODUCTION_SPREADSHEET_ID,
        PRODUCTION_SHEET_TAB, expected_sheet_id=PRODUCTION_SHEET_ID)
    if production_snapshot.headers != tuple(
            ["POST_ID", "PE_ACCOUNT_ID", "MEDIA_LINK", "CAPTION", "HASHTAGS",
             "MUSIC", "STATUS", "COMPLETED_AT", "COMPLETION_EVIDENCE"]):
        raise LiveProviderConfigurationError("Production registry readback differs from the owner contract")

    drive_folders = {
        "MADURAI_TALK": _required("A3_NE_PILOT_DRIVE_FOLDER_MADURAI_TALK"),
        "NEW_AREA_EXPRESS": _required("A3_NE_PILOT_DRIVE_FOLDER_NEW_AREA_EXPRESS"),
    }
    folder_evidence = {}
    for brand, folder_id in drive_folders.items():
        folder_evidence[brand] = drive.verify_private_pilot_folder(folder_id)
    for brand in BRANDS:
        if SAFE_AREA_MANIFEST[brand]["owner_approval"] != "APPROVED_INTERNAL_PILOT_ONLY":
            raise LiveProviderConfigurationError("Template safe-area internal pilot approval is missing")
    with tempfile.TemporaryDirectory(prefix="a3-template-verification-") as temp_dir:
        for index, brand in enumerate(BRANDS):
            drive.download_template(brand, Path(temp_dir) / f"template-{index}.png")

    isolated_sheet_id = _required("A3_NE_PILOT_SHEET_ID")
    if _required("A3_NE_PILOT_SHEET_ISOLATION_EVIDENCE") != "OWNER_CONFIRMED_DISCONNECTED_NONPUBLISHING":
        raise LiveProviderConfigurationError("Owner confirmation of the disconnected nonpublishing test Sheet is required")
    sheet_tab = os.environ.get("A3_NE_PILOT_SHEET_TAB", "Sheet1")
    pilot_sheet = sheets.verify_news_skill_pilot_sheet(isolated_sheet_id, sheet_tab,
        "OWNER_CONFIRMED_DISCONNECTED_NONPUBLISHING")

    ledger = AppsScriptLedger(sheets.session, _required("A3_NE_LEDGER_DEPLOYMENT_ID"))
    ledger.verify_remote()
    copy_provider = _load_copy_provider(editorial_provider)
    tamil_font = _tamil_font()
    template_cache = tempfile.TemporaryDirectory(prefix="a3-news-templates-")
    cached_templates: dict[str, RenderTemplate] = {}

    def load_template(brand: str) -> RenderTemplate:
        if brand not in BRANDS:
            raise LiveProviderConfigurationError("Unknown brand template")
        if brand in cached_templates:
            return cached_templates[brand]
        path = Path(template_cache.name) / f"{brand}.png"
        verified = drive.download_template(brand, path)
        result = RenderTemplate(brand, verified.path, verified.sha256, verified.size,
                                verified.safe_box, verified.protected_boxes, tamil_font)
        cached_templates[brand] = result
        return result

    def render_headline(template: RenderTemplate, headline: str, output: Path) -> Path:
        render(template.path, output, template.sha256, template.size,
               template.safe_box, template.tamil_font, headline, "",
               protected_boxes=template.protected_boxes)
        return output

    def upload_image(brand: str, operating_date_ist: str, fingerprint: str,
                     image_path: Path, expected_sha256: str):
        evidence = drive.verify_private_pilot_folder(drive_folders[brand])
        destination = DriveDestinationContract(brand, drive_folders[brand], True, evidence)
        asset = drive.upload_png(brand, operating_date_ist, fingerprint,
                                 image_path, expected_sha256, destination)
        drive.verify_private_pilot_asset(asset.file_id, drive_folders[brand])
        return asset

    return NewsSkillPilotServices(
        ledger=ledger,
        fetch_feed=lambda url: fetch_feed(url, {APPROVED_FEED}),
        editorial_decision=copy_provider.editorial_decision,
        available_fact_ids=copy_provider.available_fact_ids,
        draft_copy=copy_provider.draft_copy,
        verify_copy_claims=copy_provider.verify_copy_claims,
        load_template=load_template,
        render_headline=render_headline,
        upload_image=upload_image,
        candidate_media_url=drive.candidate_test_download_url,
        pilot_sheet=pilot_sheet,
        append_and_readback=sheets.append_news_skill_test_rows,
        image_review_approved=(lambda fingerprint, hashes: image_review is not None and
                               image_review.approves(fingerprint, hashes)),
        require_image_review=True,
        cleanup=template_cache.cleanup,
    )
