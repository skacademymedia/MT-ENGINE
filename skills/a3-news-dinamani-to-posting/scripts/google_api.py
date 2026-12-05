"""Google API helpers. Credentials are loaded by google-auth and never logged."""
from __future__ import annotations


class GoogleAuthUnavailable(RuntimeError):
    pass


def authorized_session(scopes: tuple[str, ...]):
    try:
        import google.auth
        from google.auth.transport.requests import AuthorizedSession
    except ImportError as exc:
        raise GoogleAuthUnavailable("Install the pinned google-auth[requests] dependency") from exc
    credentials, _project = google.auth.default(scopes=list(scopes))
    return AuthorizedSession(credentials)
