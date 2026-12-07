"""Authenticated Google Drive read/upload adapter with deterministic reconciliation."""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
import re
from urllib.parse import quote, urljoin, urlparse
import uuid

from PIL import Image

from compose_brand_image import Box
from google_api import authorized_session


DRIVE_API = "https://www.googleapis.com/drive/v3"
DRIVE_UPLOAD_API = "https://www.googleapis.com/upload/drive/v3"
MAX_IMAGE_BYTES = 20_000_000
MAX_GOOGLE_REDIRECTS = 3
GOOGLE_MEDIA_REDIRECT_HOSTS = frozenset({
    "www.googleapis.com", "drive.google.com", "drive.usercontent.google.com",
})
_REDIRECT_STATUSES = frozenset({301, 302, 303, 307, 308})

_MANIFEST_PATH = Path(__file__).resolve().parents[1] / "references" / "templates.json"
_MANIFEST_DATA = json.loads(_MANIFEST_PATH.read_text(encoding="utf-8"))
TEMPLATE_MANIFEST = {
    brand: {"file_id": item["file_id"], "sha256": item["sha256"], "size": (item["width"], item["height"])}
    for brand, item in _MANIFEST_DATA["templates"].items()
}
IMAGE_FOLDERS = {brand: item["upload_folder_id"] for brand, item in _MANIFEST_DATA["templates"].items()}
SAFE_AREA_MANIFEST = {
    brand: {
        "safe_box": Box(**item["safe_box"]),
        "protected_boxes": tuple(Box(**box) for box in item["protected_regions"]),
        "owner_approval": item.get("owner_approval", "PENDING"),
    }
    for brand, item in _MANIFEST_DATA.get("safe_areas", {}).items()
}


class DriveError(RuntimeError):
    pass


class UncertainDriveMutation(DriveError):
    """A write may have happened; reconcile by the same name/key before retry."""


@dataclass(frozen=True)
class DriveDestinationContract:
    brand: str
    folder_id: str
    verified_nonpublic: bool
    isolation_evidence: str | None


@dataclass(frozen=True)
class VerifiedTemplate:
    brand: str
    file_id: str
    sha256: str
    width: int
    height: int
    path: Path
    safe_box: Box
    protected_boxes: tuple[Box, ...]

    @property
    def size(self) -> tuple[int, int]:
        return (self.width, self.height)


@dataclass(frozen=True)
class UploadedAsset:
    brand: str
    file_id: str
    name: str
    sha256: str
    size: int
    web_view_link: str | None


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


class DriveClient:
    def __init__(self, session):
        self.session = session

    @staticmethod
    def _close_response(response) -> None:
        close = getattr(response, "close", None)
        if close is not None:
            close()

    def _get_google_resource(self, url: str, *, params: dict | None = None,
                             timeout: int = 30, stream: bool = False):
        """Follow only a short HTTPS redirect chain to explicit Google media hosts."""
        current_url = url
        current_params = params
        for redirect_count in range(MAX_GOOGLE_REDIRECTS + 1):
            response = self.session.get(current_url, params=current_params, timeout=timeout,
                                        stream=stream, allow_redirects=False)
            current_params = None
            if response.status_code not in _REDIRECT_STATUSES:
                if 300 <= response.status_code < 400:
                    self._close_response(response)
                    raise DriveError("Drive returned an unsupported redirect status")
                return response
            location = response.headers.get("Location")
            self._close_response(response)
            if not location:
                raise DriveError("Drive redirect omitted its target")
            if redirect_count >= MAX_GOOGLE_REDIRECTS:
                raise DriveError("Drive media redirect limit exceeded")
            target = urljoin(current_url, location)
            parsed = urlparse(target)
            try:
                port = parsed.port
            except ValueError:
                port = -1
            if (parsed.scheme != "https" or parsed.hostname not in GOOGLE_MEDIA_REDIRECT_HOSTS or
                    parsed.username is not None or parsed.password is not None or
                    port not in (None, 443) or parsed.fragment):
                raise DriveError("Drive redirect target is not an approved HTTPS Google host")
            current_url = target
        raise DriveError("Drive media redirect limit exceeded")

    @classmethod
    def from_application_default_credentials(cls, write: bool = False):
        scope = ("https://www.googleapis.com/auth/drive.file" if write else
                 "https://www.googleapis.com/auth/drive.readonly")
        return cls(authorized_session((scope,)))

    def _get_metadata(self, file_id: str) -> dict:
        response = self._get_google_resource(
            f"{DRIVE_API}/files/{quote(file_id, safe='')}",
            params={"fields": "id,name,mimeType,size,parents,webViewLink"}, timeout=30)
        if response.status_code != 200:
            raise DriveError(f"Drive metadata read failed with HTTP {response.status_code}")
        return response.json()

    def _download_bytes(self, file_id: str) -> bytes:
        response = self._get_google_resource(
            f"{DRIVE_API}/files/{quote(file_id, safe='')}",
            params={"alt": "media"}, timeout=60, stream=True)
        if response.status_code != 200:
            raise DriveError(f"Drive media read failed with HTTP {response.status_code}")
        chunks = []
        total = 0
        for chunk in response.iter_content(64 * 1024):
            if not chunk:
                continue
            total += len(chunk)
            if total > MAX_IMAGE_BYTES:
                raise DriveError("Drive PNG exceeds the configured 20 MB limit")
            chunks.append(chunk)
        return b"".join(chunks)

    def download_template(self, brand: str, destination: Path) -> VerifiedTemplate:
        try:
            expected = TEMPLATE_MANIFEST[brand]
            safe_areas = SAFE_AREA_MANIFEST[brand]
        except KeyError as exc:
            raise DriveError("Unknown template brand") from exc
        metadata = self._get_metadata(expected["file_id"])
        if metadata.get("id") != expected["file_id"] or metadata.get("mimeType") != "image/png":
            raise DriveError("Template ID or MIME type does not match the approved manifest")
        payload = self._download_bytes(expected["file_id"])
        if _sha256(payload) != expected["sha256"]:
            raise DriveError("Template SHA-256 differs from the owner-verified manifest")
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(payload)
        try:
            with Image.open(destination) as image:
                image.verify()
            with Image.open(destination) as image:
                width, height = image.size
                if (width, height) != expected["size"] or width != height:
                    raise DriveError("Template dimensions differ from the approved square PNG dimensions")
        except DriveError:
            destination.unlink(missing_ok=True)
            raise
        except Exception as exc:
            destination.unlink(missing_ok=True)
            raise DriveError("Downloaded template is not a valid PNG") from exc
        safe_box = safe_areas["safe_box"]
        protected_boxes = safe_areas["protected_boxes"]
        if (safe_box.right > width or safe_box.bottom > height or
                any(box.right > width or box.bottom > height for box in protected_boxes)):
            destination.unlink(missing_ok=True)
            raise DriveError("Measured safe/protected regions exceed verified template dimensions")
        return VerifiedTemplate(brand, expected["file_id"], expected["sha256"], width, height,
                               destination, safe_box, protected_boxes)

    def _find_by_name(self, folder_id: str, name: str) -> list[dict]:
        escaped_name = name.replace("\\", "\\\\").replace("'", "\\'")
        query = f"'{folder_id}' in parents and name = '{escaped_name}' and trashed = false"
        response = self._get_google_resource(f"{DRIVE_API}/files", params={
            "q": query, "fields": "files(id,name,mimeType,size,parents,webViewLink),nextPageToken", "pageSize": 2
        }, timeout=30)
        if response.status_code != 200:
            raise DriveError(f"Drive reconciliation query failed with HTTP {response.status_code}")
        payload = response.json()
        if payload.get("nextPageToken"):
            raise UncertainDriveMutation("Too many Drive files match one deterministic asset key")
        return payload.get("files", [])

    def _upload_multipart(self, folder_id: str, name: str, payload: bytes) -> dict:
        boundary = "a3news" + uuid.uuid4().hex
        metadata = json.dumps({"name": name, "mimeType": "image/png", "parents": [folder_id]}, separators=(",", ":")).encode()
        body = (b"--" + boundary.encode() + b"\r\nContent-Type: application/json; charset=UTF-8\r\n\r\n" +
                metadata + b"\r\n--" + boundary.encode() + b"\r\nContent-Type: image/png\r\n\r\n" +
                payload + b"\r\n--" + boundary.encode() + b"--\r\n")
        try:
            response = self.session.post(
                f"{DRIVE_UPLOAD_API}/files",
                params={"uploadType": "multipart", "fields": "id,name,mimeType,size,parents,webViewLink"},
                data=body, headers={"Content-Type": f"multipart/related; boundary={boundary}"},
                timeout=90, allow_redirects=False)
        except Exception as exc:
            raise UncertainDriveMutation(f"Upload outcome unknown for deterministic asset {name}") from exc
        if response.status_code in _REDIRECT_STATUSES:
            raise UncertainDriveMutation("Drive upload returned a redirect; reconcile the deterministic asset before retry")
        if response.status_code not in {200, 201}:
            if response.status_code >= 500:
                raise UncertainDriveMutation(f"Upload outcome unknown for deterministic asset {name}")
            raise DriveError(f"Drive upload failed with HTTP {response.status_code}")
        return response.json()

    def upload_png(self, brand: str, operating_date_ist: str, fingerprint: str,
                   image_path: Path, expected_sha256: str,
                   destination: DriveDestinationContract | None = None) -> UploadedAsset:
        if brand not in TEMPLATE_MANIFEST:
            raise DriveError("Upload brand is not in the approved template manifest")
        if (destination is None or destination.brand != brand or not destination.folder_id or
                not destination.verified_nonpublic or not destination.isolation_evidence):
            raise DriveError("A verified nonpublic Drive destination contract is required for every test upload")
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", operating_date_ist):
            raise DriveError("Operating date must use YYYY-MM-DD")
        if not re.fullmatch(r"[0-9a-f]{64}", fingerprint):
            raise DriveError("Story fingerprint must be a SHA-256 hex digest")
        payload = image_path.read_bytes()
        if len(payload) > MAX_IMAGE_BYTES or _sha256(payload) != expected_sha256:
            raise DriveError("Generated image size or SHA-256 verification failed")
        try:
            with Image.open(image_path) as image:
                image.verify()
            with Image.open(image_path) as image:
                if image.format != "PNG" or image.width != image.height:
                    raise DriveError("Generated asset must be a square PNG")
        except DriveError:
            raise
        except Exception as exc:
            raise DriveError("Generated asset is not a valid PNG") from exc
        name = f"a3_{operating_date_ist}_{fingerprint[:20]}_{brand.lower()}.png"
        folder_id = destination.folder_id
        found = self._find_by_name(folder_id, name)
        if len(found) > 1:
            raise UncertainDriveMutation("Multiple Drive files match one deterministic asset key")
        if found:
            metadata = found[0]
            if metadata.get("mimeType") != "image/png" or str(metadata.get("size")) != str(len(payload)):
                raise UncertainDriveMutation("Existing deterministic Drive name has unexpected metadata")
            file_id = metadata["id"]
            view_link = metadata.get("webViewLink")
        else:
            metadata = self._upload_multipart(folder_id, name, payload)
            if (metadata.get("mimeType") != "image/png" or folder_id not in metadata.get("parents", []) or
                    str(metadata.get("size")) != str(len(payload))):
                raise UncertainDriveMutation("Drive upload returned unexpected MIME type or parent")
            file_id = metadata.get("id")
            view_link = metadata.get("webViewLink")
            if not file_id:
                raise UncertainDriveMutation("Drive upload did not return a file ID")
        actual = self._download_bytes(file_id)
        if _sha256(actual) != expected_sha256 or len(actual) != len(payload):
            raise UncertainDriveMutation("Drive readback does not match uploaded image bytes")
        return UploadedAsset(brand, file_id, name, expected_sha256, len(actual), view_link)

    @staticmethod
    def posting_media_link(asset: UploadedAsset, pe_consumer_verified: bool) -> str:
        if not pe_consumer_verified:
            raise DriveError("The Posting Engine consumer contract is not verified")
        # Do not guess from webViewLink. A consumer-specific URL must be supplied by the verified PE contract.
        raise DriveError("A verified PE media URL formatter must be implemented from the consumer contract")
