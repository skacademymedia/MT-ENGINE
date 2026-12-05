"""Strict RSS reader for approved Dinamani feeds; never fetches article pages."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from html.parser import HTMLParser
from http.client import HTTPResponse
from urllib.error import HTTPError
from urllib.parse import urlparse
from urllib.request import HTTPRedirectHandler, Request, build_opener
import xml.etree.ElementTree as ET


class FeedError(ValueError):
    pass


MAX_FEED_BYTES = 5_000_000


class _NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


@dataclass(frozen=True)
class FeedItem:
    title: str
    link: str
    description: str
    body: str
    published_at: datetime
    guid: str
    feed_url: str


class _TextOnlyHTML(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []
        self.hidden_depth = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag.lower() in {"script", "style"}:
            self.hidden_depth += 1
        elif tag.lower() in {"p", "div", "br", "li", "h1", "h2", "h3"}:
            self.parts.append(" ")

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() in {"script", "style"} and self.hidden_depth:
            self.hidden_depth -= 1
        elif tag.lower() in {"p", "div", "br", "li", "h1", "h2", "h3"}:
            self.parts.append(" ")

    def handle_data(self, data: str) -> None:
        if not self.hidden_depth:
            self.parts.append(data)


def _text(node: ET.Element | None) -> str:
    if node is None:
        return ""
    raw = "".join(node.itertext())
    if "<" in raw and ">" in raw:
        parser = _TextOnlyHTML()
        parser.feed(raw)
        parser.close()
        raw = " ".join(parser.parts)
    return " ".join(raw.split())


def parse_rss(xml_bytes: bytes, feed_url: str) -> list[FeedItem]:
    """Parse RSS 2.0 and require article body content:encoded for sufficiency."""
    if urlparse(feed_url).hostname not in {"dinamani.com", "www.dinamani.com"}:
        raise FeedError("Feed URL host is not in the Dinamani allowlist")
    try:
        root = ET.fromstring(xml_bytes)
    except ET.ParseError as exc:
        raise FeedError("Malformed RSS XML") from exc
    if root.tag.rsplit("}", 1)[-1].lower() != "rss":
        raise FeedError("Expected RSS 2.0 document")
    channel = next((child for child in root if child.tag.rsplit("}", 1)[-1] == "channel"), None)
    if channel is None:
        raise FeedError("RSS channel missing")
    results: list[FeedItem] = []
    for item in channel:
        if item.tag.rsplit("}", 1)[-1] != "item":
            continue
        values: dict[str, str] = {}
        encoded = ""
        for child in item:
            local = child.tag.rsplit("}", 1)[-1].lower()
            if local == "encoded" and child.tag.startswith("{"):
                encoded = _text(child)
            elif local not in values:
                values[local] = _text(child)
        title, link, date = values.get("title", ""), values.get("link", ""), values.get("pubdate", "")
        if not title or not link or not date:
            continue
        article = urlparse(link)
        if article.scheme != "https" or article.hostname not in {"dinamani.com", "www.dinamani.com"}:
            raise FeedError("RSS item contains a non-Dinamani or non-HTTPS URL")
        try:
            published = parsedate_to_datetime(date)
        except (TypeError, ValueError) as exc:
            raise FeedError(f"Invalid pubDate for {link}") from exc
        if published.tzinfo is None:
            raise FeedError(f"pubDate lacks a timezone for {link}")
        body = encoded
        if not body:
            # Description is retained as metadata; it is not promoted to the approved article body.
            body = ""
        results.append(FeedItem(title, link, values.get("description", ""), body,
                                published.astimezone(timezone.utc), values.get("guid", link), feed_url))
    return results


def fetch_feed(feed_url: str, approved_feed_urls: set[str], timeout: float = 15.0,
               opener=None) -> list[FeedItem]:
    """Fetch one exact manifest-approved feed; redirects and item links are never followed."""
    parsed = urlparse(feed_url)
    if (feed_url not in approved_feed_urls or parsed.scheme != "https" or
            parsed.hostname not in {"dinamani.com", "www.dinamani.com"} or parsed.username or parsed.password):
        raise FeedError("Feed URL must exactly match an approved HTTPS Dinamani manifest entry")
    request = Request(feed_url, headers={"User-Agent": "A3-NewsEngine/1.0 RSS reader"})
    client = opener or build_opener(_NoRedirect())
    try:
        response_context = client.open(request, timeout=timeout)
    except HTTPError as exc:
        if 300 <= exc.code < 400:
            raise FeedError("Feed redirects are not followed; update the approved manifest explicitly") from exc
        raise FeedError(f"Feed returned HTTP {exc.code}") from exc
    with response_context as response:
        if response.status != 200:
            raise FeedError(f"Feed returned HTTP {response.status}")
        final_url = response.geturl()
        if final_url != feed_url:
            raise FeedError("Feed response URL changed; redirects are not accepted")
        media_type = response.headers.get_content_type().lower()
        if media_type not in {"application/rss+xml", "application/xml", "text/xml", "application/atom+xml"}:
            raise FeedError(f"Unexpected feed content type: {media_type}")
        payload = response.read(MAX_FEED_BYTES + 1)
        if len(payload) > MAX_FEED_BYTES:
            raise FeedError("Feed exceeds the 5 MB size limit")
        return parse_rss(payload, feed_url)
