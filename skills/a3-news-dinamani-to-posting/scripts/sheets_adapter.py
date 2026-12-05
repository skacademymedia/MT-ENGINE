"""Read-only Sheets contract inspector plus a hard-gated isolated pilot writer."""
from __future__ import annotations

from dataclasses import dataclass
import re
from urllib.parse import quote

from google_api import authorized_session


SHEETS_API = "https://sheets.googleapis.com/v4/spreadsheets"
PRODUCTION_SPREADSHEET_ID = "130UarXIOs1UUDbIjBL83HrUCPuVLGWmE_x7igrrEjd4"
EXPECTED_HEADERS = ["POST_ID", "PE_ACCOUNT_ID", "MEDIA_LINK", "CAPTION", "HASHTAGS", "MUSIC", "STATUS", "COMPLETED_AT", "COMPLETION_EVIDENCE"]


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
    verified_hold_status: str | None
    account_ids: tuple[str, ...]
    post_id_pattern: str | None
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
        if not contract.verified_isolated or not contract.verified_hold_status:
            raise SheetsError("An isolated nonpublishing target and verified hold status are required")
        if contract.headers != tuple(EXPECTED_HEADERS) or not contract.account_ids or not contract.post_id_pattern or not contract.consumer_media_url_contract:
            raise SheetsError("Complete verified Posting Engine contract is required before a pilot write")
        if len(rows) != 4 or any(len(row) != 9 for row in rows):
            raise SheetsError("Pilot write requires exactly four A:I rows")
        if any(row[6] != contract.verified_hold_status for row in rows):
            raise SheetsError("Pilot rows must use the verified non-dispatching hold status")
        if tuple(row[1] for row in rows) != contract.account_ids:
            raise SheetsError("Pilot account IDs differ from the verified account mapping")
        if len({row[0] for row in rows}) != 4 or any(not re.fullmatch(contract.post_id_pattern, row[0]) for row in rows):
            raise SheetsError("Pilot POST_IDs must be unique and match the verified ID grammar")
        safe_id = quote(contract.spreadsheet_id, safe="")
        range_name = quote(f"'{contract.tab}'!A:I", safe="!")
        url = f"{SHEETS_API}/{safe_id}/values/{range_name}:append"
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
