"""Read-only Sheets contract inspector plus a hard-gated isolated pilot writer."""
from __future__ import annotations

from dataclasses import dataclass
import re
from urllib.parse import quote, urlparse

from google_api import authorized_session


SHEETS_API = "https://sheets.googleapis.com/v4/spreadsheets"
PRODUCTION_SPREADSHEET_ID = "130UarXIOs1UUDbIjBL83HrUCPuVLGWmE_x7igrrEjd4"
EXPECTED_HEADERS = ["POST_ID", "PE_ACCOUNT_ID", "MEDIA_LINK", "CAPTION", "HASHTAGS", "MUSIC", "STATUS", "COMPLETED_AT", "COMPLETION_EVIDENCE"]
EXPECTED_ACCOUNT_IDS = ("ACC_01", "ACC_02", "ACC_03", "ACC_04")
POST_ID_PATTERN = r"POST_[0-9]{3,}"


class SheetsError(RuntimeError):
    pass


class UncertainSheetsMutation(SheetsError):
    pass


@dataclass(frozen=True)
class RegistrySnapshot:
    spreadsheet_id: str
    title: str
    sheet_id: int
    tab: str
    headers: tuple[str, ...]
    row_count: int


@dataclass(frozen=True)
class IsolatedPilotContract:
    spreadsheet_id: str
    tab: str
    headers: tuple[str, ...]
    verified_isolated: bool
    verified_nonpublishing: bool
    isolation_evidence: str | None
    verified_status_token: str | None
    verified_image_status_compatibility: bool
    account_ids: tuple[str, ...]
    verified_sequential_allocator: bool
    consumer_media_url_contract: str | None


class SheetsClient:
    def __init__(self, session):
        self.session = session

    @classmethod
    def from_application_default_credentials(cls, write: bool = False):
        scope = ("https://www.googleapis.com/auth/spreadsheets" if write else
                 "https://www.googleapis.com/auth/spreadsheets.readonly")
        return cls(authorized_session((scope,)))

    def read_registry(self, spreadsheet_id: str, tab: str = "Sheet1", expected_sheet_id: int | None = None) -> RegistrySnapshot:
        safe_id = quote(spreadsheet_id, safe="")
        meta = self.session.get(f"{SHEETS_API}/{safe_id}", params={
            "fields": "spreadsheetId,properties(title),sheets(properties(sheetId,title))"
        }, timeout=30)
        if meta.status_code != 200:
            raise SheetsError(f"Spreadsheet metadata read failed with HTTP {meta.status_code}")
        metadata = meta.json()
        matching = [s["properties"] for s in metadata.get("sheets", []) if s.get("properties", {}).get("title") == tab]
        if len(matching) != 1:
            raise SheetsError(f"Expected one tab named {tab}")
        props = matching[0]
        sheet_id = int(props["sheetId"])
        if expected_sheet_id is not None and sheet_id != expected_sheet_id:
            raise SheetsError("Sheet ID differs from the requested contract")
        range_name = quote(f"'{tab}'!A:I", safe="!")
        values = self.session.get(f"{SHEETS_API}/{safe_id}/values/{range_name}", params={"majorDimension": "ROWS"}, timeout=30)
        if values.status_code != 200:
            raise SheetsError(f"Registry value read failed with HTTP {values.status_code}")
        rows = values.json().get("values", [])
        headers = tuple(rows[0]) if rows else ()
        if headers != tuple(EXPECTED_HEADERS):
            raise SheetsError("Live registry headers differ from the expected A:I contract")
        return RegistrySnapshot(spreadsheet_id, metadata.get("properties", {}).get("title", ""),
                                sheet_id, tab, headers, max(0, len(rows) - 1))

    def append_isolated_group(self, contract: IsolatedPilotContract, rows: list[list[str]]) -> tuple[dict, list[list[str]]]:
        if contract.spreadsheet_id == PRODUCTION_SPREADSHEET_ID:
            raise SheetsError("Experimental writes to the production registry are prohibited")
        if (not contract.verified_isolated or not contract.verified_nonpublishing or
                not contract.isolation_evidence):
            raise SheetsError("A proven isolated nonpublishing target and isolation evidence are required")
        if contract.verified_status_token != "reel" or not contract.verified_image_status_compatibility:
            raise SheetsError("STATUS=reel must be verified as a valid nonpublishing static-image input")
        if (contract.headers != tuple(EXPECTED_HEADERS) or contract.account_ids != EXPECTED_ACCOUNT_IDS or
                not contract.verified_sequential_allocator or not contract.consumer_media_url_contract):
            raise SheetsError("Complete verified Posting Engine contract is required before a pilot write")
        if len(rows) != 4 or any(len(row) != 9 for row in rows):
            raise SheetsError("Pilot write requires exactly four A:I rows")
        if any(row[6] != "reel" for row in rows):
            raise SheetsError("Pilot rows must use the owner-approved STATUS=reel token")
        if tuple(row[1] for row in rows) != contract.account_ids:
            raise SheetsError("Pilot account IDs differ from the verified account mapping")
        numeric_ids = []
        for row in rows:
            match = re.fullmatch(POST_ID_PATTERN, row[0])
            if not match or int(row[0][5:]) < 1 or f"POST_{int(row[0][5:]):03d}" != row[0]:
                raise SheetsError("POST_ID must use canonical sequential POST_001, POST_002, ... formatting")
            numeric_ids.append(int(row[0][5:]))
            if not row[2] or urlparse(row[2]).scheme != "https":
                raise SheetsError("MEDIA_LINK must be the verified HTTPS consumer-download URL")
            media = urlparse(row[2])
            if media.hostname == "drive.google.com" and "/file/d/" in media.path:
                raise SheetsError("A Google Drive view page is not a verified direct consumer media URL")
            if row[3].count("Source: Dinamani") != 1 or not row[3].rstrip().endswith("Source: Dinamani"):
                raise SheetsError("CAPTION must end with exactly one Source: Dinamani acknowledgment")
            tags = re.findall(r"#[\w\u0B80-\u0BFF]+", row[4], flags=re.UNICODE)
            if len(tags) != 3 or len({tag.casefold() for tag in tags}) != 3:
                raise SheetsError("HASHTAGS must contain exactly three distinct hashtag tokens")
            if re.sub(r"#[\w\u0B80-\u0BFF]+", "", row[4], flags=re.UNICODE).strip():
                raise SheetsError("HASHTAGS may contain only the three hashtag tokens")
            if row[5] or row[7] or row[8]:
                raise SheetsError("MUSIC, COMPLETED_AT, and COMPLETION_EVIDENCE must be blank")
        if len(set(numeric_ids)) != 4 or numeric_ids != list(range(numeric_ids[0], numeric_ids[0] + 4)):
            raise SheetsError("Four pilot POST_IDs must be unique and sequential")
        safe_id = quote(contract.spreadsheet_id, safe="")
        range_name = quote(f"'{contract.tab}'!A:I", safe="!")
        url = f"{SHEETS_API}/{safe_id}/values/{range_name}:append"
        # Reconcile first so retrying after a timeout cannot blindly duplicate rows.
        existing_range = quote(f"'{contract.tab}'!A2:I", safe="!")
        existing_response = self.session.get(f"{SHEETS_API}/{safe_id}/values/{existing_range}", timeout=30)
        if existing_response.status_code != 200:
            raise SheetsError(f"Isolated pilot preflight read failed with HTTP {existing_response.status_code}")
        existing_rows = existing_response.json().get("values", [])
        wanted_ids = {row[0] for row in rows}
        matched = [list(row) + [""] * (9 - len(row)) for row in existing_rows if row and row[0] in wanted_ids]
        if matched:
            normalized_existing = {row[0]: row[:9] for row in matched}
            expected_by_id = {row[0]: row for row in rows}
            if (len(normalized_existing) == 4 and len(matched) == 4 and
                    normalized_existing == expected_by_id):
                return {"reconciled": True, "updatedRange": None}, matched
            raise UncertainSheetsMutation("One or more sequential IDs already exist; reconcile exact rows before retry")
        try:
            result = self.session.post(url, params={"valueInputOption": "RAW", "insertDataOption": "INSERT_ROWS"},
                                      json={"majorDimension": "ROWS", "values": rows}, timeout=30)
        except Exception as exc:
            raise UncertainSheetsMutation("Isolated append outcome is unknown; reconcile before retry") from exc
        if result.status_code != 200:
            error_type = UncertainSheetsMutation if result.status_code >= 500 else SheetsError
            raise error_type(f"Isolated pilot append returned HTTP {result.status_code}; reconcile before retry")
        # Read back exactly the appended range before reporting an accepted pilot.
        updated = result.json().get("updates", {}).get("updatedRange")
        if not updated:
            raise UncertainSheetsMutation("Append response lacks updatedRange; pilot remains uncertain")
        readback = self.session.get(f"{SHEETS_API}/{safe_id}/values/{quote(updated, safe='!')}", timeout=30)
        if readback.status_code != 200:
            raise UncertainSheetsMutation("Pilot readback failed; reconcile before retry")
        observed = readback.json().get("values", [])
        normalized = [list(row) + [""] * (9 - len(row)) for row in observed]
        expected = [list(row) for row in rows]
        if normalized != expected:
            raise UncertainSheetsMutation("Pilot rows were not verified by exact readback")
        return result.json(), observed
