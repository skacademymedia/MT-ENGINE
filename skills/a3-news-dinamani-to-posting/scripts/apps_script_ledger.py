"""Durable News Skill ledger client backed by an Apps Script LockService."""
from __future__ import annotations

from dataclasses import dataclass
from urllib.parse import quote

from ledger_contract import (LedgerCapabilities, LedgerError,
                             NEWS_SKILL_ACCEPTED_STATE,
                             RECONCILED_NO_EXTERNAL_EFFECT_STATE,
                             StoryReservation)


SCRIPT_API = "https://script.googleapis.com/v1/scripts"
LEDGER_SCHEMA = "a3-news-skill-ledger-v1"


class AppsScriptLedgerError(LedgerError):
    pass


@dataclass(frozen=True)
class NewsStoryClaim:
    operating_date_ist: str
    fingerprint: str
    run_id: str
    story_ordinal: int
    idempotency_key: str
    state: str


class AppsScriptLedger:
    """All state transitions are executed by one locked, deployed Apps Script."""

    def __init__(self, session, deployment_id: str):
        if not deployment_id or any(char not in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_-" for char in deployment_id):
            raise AppsScriptLedgerError("A valid Apps Script executable deployment ID is required")
        self.session = session
        self.deployment_id = deployment_id
        self._leases: dict[str, dict[str, str]] = {}
        self.capabilities = LedgerCapabilities(False, False, False, False, False, False, False)

    def _run(self, command: dict) -> dict:
        # The Execution API path parameter is named scriptId, but Google's
        # discovery contract requires a Deployment ID for executable APIs
        # deployed from the new Apps Script IDE.
        url = f"{SCRIPT_API}/{quote(self.deployment_id, safe='')}:run"
        try:
            response = self.session.post(url, json={
                "function": "runLedgerCommand",
                "parameters": [command],
                "devMode": False,
            }, timeout=40)
        except Exception as exc:
            raise AppsScriptLedgerError("Apps Script ledger request outcome is unknown") from exc
        if response.status_code != 200:
            raise AppsScriptLedgerError(f"Apps Script ledger returned HTTP {response.status_code}")
        try:
            body = response.json()
        except Exception as exc:
            raise AppsScriptLedgerError("Apps Script ledger returned invalid JSON") from exc
        if not isinstance(body, dict) or body.get("error"):
            # Google error details can contain deployment data; expose only a
            # stable classification to callers and run manifests.
            raise AppsScriptLedgerError("Apps Script execution failed; inspect the Apps Script execution log")
        result = body.get("response", {}).get("result")
        if not isinstance(result, dict):
            raise AppsScriptLedgerError("Apps Script ledger response has no result object")
        return result

    def verify_remote(self) -> dict:
        result = self._run({"op": "ping"})
        if (result.get("schema") != LEDGER_SCHEMA or result.get("lock") != "SCRIPT_LOCK" or
                result.get("timezone") != "Asia/Kolkata" or result.get("ready") is not True or
                not str(result.get("spreadsheetTitle", "")).startswith("A3 NEWS SKILL LEDGER - PRIVATE") or
                result.get("spreadsheetId") == "130UarXIOs1UUDbIjBL83HrUCPuVLGWmE_x7igrrEjd4"):
            raise AppsScriptLedgerError("Deployed Apps Script does not satisfy the News Skill ledger contract")
        self.capabilities = LedgerCapabilities(
            shared_across_cloud_tasks=True,
            atomic_story_claim=True,
            atomic_global_post_id_sequence=False,
            durable_pre_dispatch_journal=True,
            uncertainty_reconciliation=True,
            all_pe_writers_share_allocator=False,
            atomic_run_lease=True,
        )
        return result

    def acquire_writer_lease(self, operating_date_ist: str, slot: str, run_id: str) -> bool:
        result = self._run({"op": "acquire", "date": operating_date_ist, "slot": slot, "runId": run_id})
        if result.get("acquired") is True and isinstance(result.get("fence"), int):
            self._leases[operating_date_ist] = {"slot": slot, "runId": run_id, "fence": str(result["fence"])}
            return True
        return False

    def release_writer_lease(self, operating_date_ist: str, slot: str, run_id: str) -> None:
        lease = self._lease(operating_date_ist, slot, run_id)
        self._run({"op": "release", "date": operating_date_ist, **lease})
        self._leases.pop(operating_date_ist, None)

    def begin_run(self, operating_date_ist: str, slot: str, run_id: str) -> None:
        lease = self._lease(operating_date_ist, slot, run_id)
        self._run({"op": "begin", "date": operating_date_ist, **lease})

    def _lease(self, operating_date_ist: str, slot: str, run_id: str) -> dict[str, str]:
        lease = self._leases.get(operating_date_ist)
        if not lease or lease.get("slot") != slot or lease.get("runId") != run_id:
            raise AppsScriptLedgerError("No current writer lease exists for this invocation")
        return {"slot": slot, "runId": run_id, "fence": lease["fence"]}

    def _state(self, operating_date_ist: str) -> dict:
        return self._run({"op": "state", "date": operating_date_ist})

    def has_uncertain_mutations(self, operating_date_ist: str) -> bool:
        return bool(self._state(operating_date_ist).get("uncertain"))

    def used_fingerprints(self, operating_date_ist: str) -> set[str]:
        return set(self._state(operating_date_ist).get("fingerprints", []))

    def accepted_story_count(self, operating_date_ist: str) -> int:
        return int(self._state(operating_date_ist).get("reservedCount", 0))

    def story_states(self, operating_date_ist: str) -> dict[str, str]:
        stories = self._state(operating_date_ist).get("stories", {})
        if not isinstance(stories, dict):
            raise AppsScriptLedgerError("Apps Script ledger returned invalid story state")
        return {fingerprint: str(value.get("state", "UNKNOWN"))
                for fingerprint, value in stories.items() if isinstance(value, dict)}

    def reserve_news_story(self, operating_date_ist: str, fingerprint: str, run_id: str,
                           slot: str, source_url: str, source_guid: str,
                           source_body_sha256: str) -> NewsStoryClaim:
        lease = self._lease(operating_date_ist, slot, run_id)
        result = self._run({"op": "reserve", "date": operating_date_ist,
                            "fingerprint": fingerprint, "sourceUrl": source_url,
                            "sourceGuid": source_guid, "sourceBodySha256": source_body_sha256,
                            **lease})
        if result.get("reserved") is not True or not isinstance(result.get("storyOrdinal"), int):
            raise AppsScriptLedgerError(str(result.get("reason", "Atomic story reservation failed")))
        return NewsStoryClaim(operating_date_ist, fingerprint, run_id,
                              result["storyOrdinal"], f"{operating_date_ist}:{fingerprint}",
                              str(result.get("state", "RESERVED")))

    def journal(self, claim: NewsStoryClaim, slot: str, state: str, evidence: dict[str, str]) -> None:
        lease = self._lease(claim.operating_date_ist, slot, claim.run_id)
        if not state or not isinstance(evidence, dict):
            raise AppsScriptLedgerError("Ledger transition requires a state and evidence map")
        self._run({"op": "transition", "date": claim.operating_date_ist,
                   "fingerprint": claim.fingerprint, "storyOrdinal": claim.story_ordinal,
                   "state": state, "evidence": evidence, **lease})

    def reconcile_no_external_effect(self, operating_date_ist: str, slot: str, run_id: str,
                                     fingerprint: str, evidence: dict[str, str]) -> str:
        """Close a failed reservation only after a documented no-provider-write readback."""
        required = ("reconciliation_ref", "reconciliation_method", "reconciliation_notes")
        if (not isinstance(evidence, dict) or evidence.get("provider_effects") != "none_verified" or
                any(not isinstance(evidence.get(key), str) or not evidence[key].strip() for key in required)):
            raise AppsScriptLedgerError("No-effect reconciliation requires a reference, method, notes, and provider_effects=none_verified")

        before = self._state(operating_date_ist).get("stories", {}).get(fingerprint)
        if not isinstance(before, dict):
            raise AppsScriptLedgerError("Cannot reconcile a story that has no durable reservation")
        if before.get("state") in {NEWS_SKILL_ACCEPTED_STATE, RECONCILED_NO_EXTERNAL_EFFECT_STATE}:
            raise AppsScriptLedgerError("Story is already in a resolved state")
        if not self.acquire_writer_lease(operating_date_ist, slot, run_id):
            raise AppsScriptLedgerError("Another invocation owns the IST-day writer lease")
        try:
            self.begin_run(operating_date_ist, slot, run_id)
            current = self._state(operating_date_ist).get("stories", {}).get(fingerprint)
            if not isinstance(current, dict):
                raise AppsScriptLedgerError("Story reservation disappeared before reconciliation")
            if current.get("state") in {NEWS_SKILL_ACCEPTED_STATE, RECONCILED_NO_EXTERNAL_EFFECT_STATE}:
                raise AppsScriptLedgerError("Story became resolved before reconciliation")
            ordinal = current.get("ordinal")
            if not isinstance(ordinal, int) or ordinal < 1:
                raise AppsScriptLedgerError("Story reservation has no valid ordinal")
            claim = NewsStoryClaim(operating_date_ist, fingerprint, run_id, ordinal,
                                   f"{operating_date_ist}:{fingerprint}", str(current.get("state", "UNKNOWN")))
            self.journal(claim, slot, RECONCILED_NO_EXTERNAL_EFFECT_STATE, evidence)
            return RECONCILED_NO_EXTERNAL_EFFECT_STATE
        finally:
            self.release_writer_lease(operating_date_ist, slot, run_id)

    # The older global-ID ledger interface is deliberately unavailable. News
    # Skill staging uses isolated provisional IDs; PE allocation is separate.
    def reserve_story(self, *args, **kwargs) -> StoryReservation:
        raise AppsScriptLedgerError("Global POST_ID allocation is pending the Posting Engine shared allocator")

    def transition(self, reservation: StoryReservation, state: str, evidence: dict[str, str]) -> None:
        raise AppsScriptLedgerError("Global POST_ID ledger transitions are not part of the News Skill ledger contract")
