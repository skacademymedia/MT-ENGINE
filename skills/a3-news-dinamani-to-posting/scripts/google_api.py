"""Google API helpers with explicit, refreshable OAuth secret bindings."""
from __future__ import annotations

import json
import os
import re


class GoogleAuthUnavailable(RuntimeError):
    pass


class GoogleCredentialBindingError(GoogleAuthUnavailable):
    """A secure runtime binding is missing or is not an authorized-user token."""


_BINDING_NAME = re.compile(r"[A-Z][A-Z0-9_]{2,80}")
_GOOGLE_TOKEN_URI = "https://oauth2.googleapis.com/token"


def authorized_session_from_binding(binding_name: str, scopes: tuple[str, ...]):
    """Build an auto-refreshing session from a secure authorized-user secret.

    The environment variable must contain an OAuth authorized-user credential
    object created by Google's consent flow. Client ID/secret JSON alone is
    deliberately rejected. No ADC fallback is attempted.
    """
    if not _BINDING_NAME.fullmatch(binding_name):
        raise GoogleCredentialBindingError("Invalid Google credential binding name")
    encoded = os.environ.get(binding_name)
    if not encoded:
        raise GoogleCredentialBindingError(f"Required Google credential binding is missing: {binding_name}")
    try:
        info = json.loads(encoded)
    except (TypeError, ValueError, json.JSONDecodeError) as exc:
        raise GoogleCredentialBindingError(f"Google credential binding {binding_name} is not valid JSON") from exc
    if not isinstance(info, dict) or info.get("type") != "authorized_user":
        raise GoogleCredentialBindingError(
            f"Google credential binding {binding_name} must contain an authorized_user token; client credentials are insufficient"
        )
    if (not isinstance(info.get("client_id"), str) or not info["client_id"] or
            not isinstance(info.get("client_secret"), str) or not info["client_secret"] or
            not isinstance(info.get("refresh_token"), str) or not info["refresh_token"] or
            info.get("token_uri") != _GOOGLE_TOKEN_URI):
        raise GoogleCredentialBindingError(f"Google credential binding {binding_name} is incomplete or uses an unapproved token endpoint")
    if not scopes or any(not isinstance(scope, str) or not scope.startswith("https://www.googleapis.com/auth/") for scope in scopes):
        raise GoogleCredentialBindingError("Google API scopes must be explicit HTTPS Google authorization scopes")
    try:
        from google.oauth2.credentials import Credentials
        from google.auth.transport.requests import AuthorizedSession
    except ImportError as exc:
        raise GoogleAuthUnavailable("Install the pinned google-auth[requests] dependency") from exc
    try:
        credentials = Credentials.from_authorized_user_info(info, scopes=list(scopes))
    except (ValueError, KeyError, TypeError) as exc:
        raise GoogleCredentialBindingError(f"Google credential binding {binding_name} is malformed") from exc
    if credentials.refresh_token is None:
        raise GoogleCredentialBindingError(f"Google credential binding {binding_name} has no refresh token")
    return AuthorizedSession(credentials)


def authorized_session(scopes: tuple[str, ...]):
    """Legacy ADC helper retained for callers that explicitly choose ADC."""
    try:
        import google.auth
        from google.auth.transport.requests import AuthorizedSession
    except ImportError as exc:
        raise GoogleAuthUnavailable("Install the pinned google-auth[requests] dependency") from exc
    credentials, _project = google.auth.default(scopes=list(scopes))
    return AuthorizedSession(credentials)
