"""Synchronize public Tistory RSS metadata into _data/posts.json safely."""

from __future__ import annotations

import argparse
import json
import re
import sys
import socket
import time
from datetime import datetime
from email.utils import parsedate_to_datetime
from html import unescape
from html.parser import HTMLParser
from pathlib import Path
from typing import Callable
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit, urlunsplit
from urllib.request import Request, urlopen

import feedparser


ROOT = Path(__file__).resolve().parents[1]
BLOG_FILE = ROOT / "_data" / "blog.yml"
POSTS_FILE = ROOT / "_data" / "posts.json"
CATEGORIES = ("Paper Review", "Research Notes", "AI Trends")

POST_STATUS_PUBLIC = "public"
POST_STATUS_UNAVAILABLE = "unavailable"
POST_STATUS_UNKNOWN = "unknown"
STATUS_TIMEOUT_SECONDS = 12
STATUS_CHECK_INTERVAL_SECONDS = 0.5
MAX_STATUS_BODY_BYTES = 256 * 1024

# Tistory currently uses a themed error document for both private/inaccessible
# and missing articles. Keep these exact phrases narrow so ordinary article text
# cannot cause a post to be deleted from the public listing.
TISTORY_UNAVAILABLE_MARKERS = (
    "".join(map(chr, (0xad8c, 0xd55c, 0xc774, 0x20, 0xc5c6, 0xac70, 0xb098, 0x20, 0xc874, 0xc7ac, 0xd558, 0xc9c0, 0x20, 0xc54a, 0xb294, 0x20, 0xd398, 0xc774, 0xc9c0, 0xc785, 0xb2c8, 0xb2e4))),
    "".join(map(chr, (0xc0ad, 0xc81c, 0xb418, 0xc5c8, 0xac70, 0xb098, 0x20, 0xc874, 0xc7ac, 0xd558, 0xc9c0, 0x20, 0xc54a, 0xb294, 0x20, 0xac8c, 0xc2dc, 0xae00, 0xc785, 0xb2c8, 0xb2e4))),
    "".join(map(chr, (0xc798, 0xbabb, 0xb41c, 0x20, 0xc8fc, 0xc18c, 0xc774, 0xac70, 0xb098, 0x20, 0xbe44, 0xacf5, 0xac1c, 0x20, 0xb610, 0xb294, 0x20, 0xc0ad, 0xc81c, 0xb41c, 0x20, 0xae00, 0xc785, 0xb2c8, 0xb2e4))),
)


class VisibleText(HTMLParser):
    """Extract the first meaningful paragraph while skipping non-content markup."""

    SKIP_TAGS = {"script", "style", "iframe", "noscript", "svg", "form"}
    SKIP_HINTS = ("advert", "sponsor", "promotion")

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.skip_stack: list[str] = []
        self.paragraph_depth = 0
        self.paragraphs: list[str] = []
        self.current: list[str] = []
        self.fallback: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attrs_map = {key.lower(): (value or "").lower() for key, value in attrs}
        hint = " ".join((attrs_map.get("class", ""), attrs_map.get("id", "")))
        if self.skip_stack:
            self.skip_stack.append(tag)
            return
        if tag in self.SKIP_TAGS or any(value in hint for value in self.SKIP_HINTS):
            self.skip_stack.append(tag)
            return
        if tag == "p":
            if self.paragraph_depth == 0:
                self.current = []
            self.paragraph_depth += 1

    def handle_endtag(self, tag: str) -> None:
        if self.skip_stack:
            if tag in self.skip_stack:
                self.skip_stack = self.skip_stack[: len(self.skip_stack) - 1 - self.skip_stack[::-1].index(tag)]
            return
        if tag == "p" and self.paragraph_depth:
            self.paragraph_depth -= 1
            if self.paragraph_depth == 0:
                text = normalize_space(" ".join(self.current))
                if text:
                    self.paragraphs.append(text)
                self.current = []

    def handle_data(self, data: str) -> None:
        if self.skip_stack:
            return
        text = normalize_space(data)
        if not text:
            return
        self.fallback.append(text)
        if self.paragraph_depth:
            self.current.append(text)


def normalize_space(value: str) -> str:
    return re.sub(r"\s+", " ", value).strip()


def first_text_paragraph(value: str) -> str:
    parser = VisibleText()
    parser.feed(value or "")
    parser.close()
    return parser.paragraphs[0] if parser.paragraphs else normalize_space(" ".join(parser.fallback))


def read_blog_config() -> tuple[str, str]:
    values: dict[str, str] = {}
    for line in BLOG_FILE.read_text(encoding="utf-8").splitlines():
        match = re.fullmatch(r"\s*(site_url|rss_url):\s*(['\"]?)(.*?)\2\s*(?:#.*)?", line)
        if match:
            values[match.group(1)] = match.group(3).strip()
    return values.get("site_url", ""), values.get("rss_url", "")


def map_category(entry: dict) -> str:
    """Map only an exact known top-level Tistory category; unknown stays blank."""
    for tag in entry.get("tags", []):
        term = normalize_space(str(tag.get("term", "")))
        # Tistory may include a full child path; its first path segment is the parent.
        parent = re.split(r"\s*(?:/|>|»|\|)\s*", term, maxsplit=1)[0]
        for category in CATEGORIES:
            if parent.casefold() == category.casefold():
                return category
    return ""


def clean_title(value: str, category: str) -> str:
    title = first_text_paragraph(value)
    if category in CATEGORIES:
        bracketed = re.compile(rf"^\[{re.escape(category)}\]\s*", re.IGNORECASE)
        plain = re.compile(rf"^{re.escape(category)}\s*(?::|：|\||-|–|—)\s*", re.IGNORECASE)
        title = bracketed.sub("", title, count=1).strip()
        title = plain.sub("", title, count=1).strip()
    return title


def published_at(entry: dict) -> str:
    for field in ("published", "updated"):
        value = entry.get(field)
        if value:
            try:
                parsed = parsedate_to_datetime(value)
                return parsed.isoformat()
            except (TypeError, ValueError, OverflowError):
                pass
    for field in ("published_parsed", "updated_parsed"):
        value = entry.get(field)
        if value:
            try:
                return datetime(*value[:6]).isoformat()
            except (TypeError, ValueError, OverflowError):
                pass
    return ""


def is_explicitly_nonpublic(entry: dict) -> bool:
    for key in ("visibility", "status", "access", "tistory_visibility", "tistory_status"):
        value = str(entry.get(key, "")).strip().casefold()
        if value in {"private", "deleted", "draft", "hidden", "false", "0"}:
            return True
    return False


def normalize(entry: dict) -> dict | None:
    url = str(entry.get("link") or "").strip()
    category = map_category(entry)
    title = clean_title(str(entry.get("title") or ""), category)
    if not url.startswith(("https://", "http://")) or not title:
        return None

    summary_source = entry.get("summary") or entry.get("description") or ""
    if not summary_source and entry.get("content"):
        summary_source = entry["content"][0].get("value", "")
    description = first_text_paragraph(str(summary_source))
    identity = str(entry.get("id") or url).strip()
    return {
        "id": identity,
        "title": title,
        "description": description,
        "category": category,
        "published_at": published_at(entry),
        "url": url,
    }


def parse_feed(feed_bytes: bytes):
    feed = feedparser.parse(feed_bytes)
    if feed.bozo:
        raise ValueError(f"Invalid RSS response: {feed.bozo_exception}")
    if not feed.version:
        raise ValueError("Response is not a recognized RSS or Atom feed.")
    return feed


def normalized_url_key(value: str) -> str:
    """Normalize harmless URL differences while retaining meaningful query strings."""
    try:
        parsed = urlsplit(str(value).strip())
    except ValueError:
        return str(value).strip()
    if not parsed.scheme or not parsed.netloc:
        return str(value).strip()
    path = parsed.path or "/"
    if path != "/":
        path = path.rstrip("/")
    return urlunsplit((parsed.scheme.casefold(), parsed.netloc.casefold(), path, parsed.query, ""))


def _find_post_index(posts: list[dict], identity: str, url: str) -> int | None:
    identity = str(identity or "").strip()
    url_key = normalized_url_key(url) if url else ""
    for index, post in enumerate(posts):
        if identity and str(post.get("id") or "").strip() == identity:
            return index
        if url_key and normalized_url_key(post.get("url", "")) == url_key:
            return index
    return None


def _clean_html_text(value: str) -> str:
    value = re.sub(r"(?is)<(script|style|noscript)\b[^>]*>.*?</\1\s*>", " ", value or "")
    return normalize_space(unescape(re.sub(r"(?s)<[^>]+>", " ", value)))


def _meta_content_tags(body: str) -> list[dict[str, str]]:
    tags: list[dict[str, str]] = []
    for tag in re.findall(r"(?is)<meta\b[^>]*>", body):
        attrs = {key.casefold(): unescape(value) for key, _, value in re.findall(r"([\w:-]+)\s*=\s*([\"'])(.*?)\2", tag)}
        tags.append(attrs)
    for tag in re.findall(r"(?is)<link\b[^>]*>", body):
        attrs = {key.casefold(): unescape(value) for key, _, value in re.findall(r"([\w:-]+)\s*=\s*([\"'])(.*?)\2", tag)}
        if "canonical" in attrs.get("rel", "").casefold():
            attrs["_canonical"] = attrs.get("href", "")
            tags.append(attrs)
    return tags


def classify_post_response(url: str, status: int, final_url: str, body: bytes) -> str:
    """Classify only a positively identified Tistory error or article page."""
    expected = urlsplit(url)
    final = urlsplit(final_url)
    _, rss_url = read_blog_config()
    allowed_host = (urlsplit(rss_url).hostname or "").casefold()
    if not allowed_host or (expected.hostname or "").casefold() != allowed_host:
        return POST_STATUS_UNKNOWN
    if (final.hostname or "").casefold() != allowed_host:
        return POST_STATUS_UNKNOWN
    # Rate limits, transient server failures, and service errors are never deletion evidence.
    if status in {408, 425, 429} or status >= 500:
        return POST_STATUS_UNKNOWN

    try:
        html = body.decode("utf-8-sig", errors="replace")
    except AttributeError:
        html = str(body)
    text = _clean_html_text(html).casefold()
    has_tistory_error_layout = bool(
        re.search(r"class\s*=\s*[\"'][^\"']*\bcontent_error\b", html, re.IGNORECASE)
        or re.search(r"class\s*=\s*[\"'][^\"']*\btit_error\b", html, re.IGNORECASE)
    )
    has_unavailable_message = any(normalize_space(marker).casefold() in text for marker in TISTORY_UNAVAILABLE_MARKERS)
    if status in {200, 401, 403, 404, 410} and has_tistory_error_layout and has_unavailable_message:
        return POST_STATUS_UNAVAILABLE

    # A 200 is considered public only when it remains at the requested article
    # URL and the page's canonical/og:url identifies that exact same article.
    # Any redirect to another page stays ambiguous and therefore preserves data.
    if status == 200 and normalized_url_key(final_url) == normalized_url_key(url):
        if re.search(r"<article\b[^>]*class\s*=\s*[\"'][^\"']*\bentry\b", html, re.IGNORECASE):
            article_urls = [tag.get("content", "") for tag in _meta_content_tags(html) if tag.get("property", "").casefold() == "og:url"]
            article_urls.extend(tag.get("_canonical", "") for tag in _meta_content_tags(html) if tag.get("_canonical"))
            for article_url in article_urls:
                parsed_article = urlsplit(article_url)
                if (parsed_article.hostname or "").casefold() == allowed_host and parsed_article.path:
                    if normalized_url_key(article_url) == normalized_url_key(url):
                        return POST_STATUS_PUBLIC
    return POST_STATUS_UNKNOWN


def check_post_status(url: str) -> str:
    """Fetch a Tistory post and return public/unavailable/unknown conservatively."""
    _, rss_url = read_blog_config()
    allowed_host = (urlsplit(rss_url).hostname or "").casefold()
    if (urlsplit(url).hostname or "").casefold() != allowed_host:
        return POST_STATUS_UNKNOWN
    request = Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0 (compatible; SiHyeonPaikWebsite/1.1; +https://paiksihyeon.github.io/)",
            "Accept": "text/html,application/xhtml+xml",
        },
    )
    try:
        with urlopen(request, timeout=STATUS_TIMEOUT_SECONDS) as response:
            body = response.read(MAX_STATUS_BODY_BYTES)
            return classify_post_response(url, response.status, response.geturl(), body)
    except HTTPError as response:
        try:
            body = response.read(MAX_STATUS_BODY_BYTES)
            return classify_post_response(url, response.code, response.geturl(), body)
        finally:
            response.close()
    except (URLError, TimeoutError, socket.timeout, OSError):
        return POST_STATUS_UNKNOWN


def sync_with_stats(
    feed_bytes: bytes,
    existing: list[dict],
    *,
    status_checker: Callable[[str], str] = check_post_status,
    request_interval: float = STATUS_CHECK_INTERVAL_SECONDS,
) -> tuple[list[dict], dict[str, int]]:
    feed = parse_feed(feed_bytes)
    if not feed.entries:
        # An empty feed cannot establish whether an entire blog is empty or the RSS is truncated.
        stats = {
            "added": 0, "updated": 0, "unchanged": 0, "removed": 0,
            "retained": len(existing), "status_checked": 0, "status_check_failed": 0,
            "duplicates_removed": 0, "total": len(existing),
        }
        return [dict(post) for post in existing], stats

    result: list[dict] = []
    seen_ids: set[str] = set()
    seen_urls: set[str] = set()
    duplicates_removed = 0
    for post in existing:
        identity = str(post.get("id") or "").strip()
        url_key = normalized_url_key(post.get("url", "")) if post.get("url") else ""
        if (identity and identity in seen_ids) or (url_key and url_key in seen_urls):
            duplicates_removed += 1
            continue
        result.append(dict(post))
        if identity:
            seen_ids.add(identity)
        if url_key:
            seen_urls.add(url_key)

    stats = {
        "added": 0, "updated": 0, "unchanged": 0, "removed": duplicates_removed,
        "retained": 0, "status_checked": 0, "status_check_failed": 0,
        "duplicates_removed": duplicates_removed, "total": 0,
    }
    observed_ids: set[str] = set()
    observed_urls: set[str] = set()

    for entry in feed.entries:
        identity = str(entry.get("id") or entry.get("link") or "").strip()
        url = str(entry.get("link") or "").strip()
        if identity:
            observed_ids.add(identity)
        if url:
            observed_urls.add(normalized_url_key(url))
        index = _find_post_index(result, identity, url)
        if is_explicitly_nonpublic(entry):
            if index is not None:
                result.pop(index)
                stats["removed"] += 1
            continue

        post = normalize(entry)
        if not post:
            continue
        index = _find_post_index(result, post["id"], post["url"])
        if index is None:
            result.append(post)
            stats["added"] += 1
        else:
            previous = result[index]
            # Missing fields in a partial RSS update do not erase known metadata.
            merged = {**previous, **{key: value for key, value in post.items() if value or key == "category"}}
            if merged == previous:
                stats["unchanged"] += 1
            else:
                stats["updated"] += 1
            result[index] = merged

    kept: list[dict] = []
    last_check = 0.0
    for post in result:
        identity = str(post.get("id") or "").strip()
        url = str(post.get("url") or "").strip()
        if (identity and identity in observed_ids) or (url and normalized_url_key(url) in observed_urls):
            kept.append(post)
            continue
        if not url:
            kept.append(post)
            stats["retained"] += 1
            stats["status_check_failed"] += 1
            continue
        elapsed = time.monotonic() - last_check
        if last_check and request_interval > elapsed:
            time.sleep(request_interval - elapsed)
        last_check = time.monotonic()
        stats["status_checked"] += 1
        try:
            status = status_checker(url)
        except Exception:
            status = POST_STATUS_UNKNOWN
        if status == POST_STATUS_UNAVAILABLE:
            stats["removed"] += 1
            continue
        kept.append(post)
        stats["retained"] += 1
        if status != POST_STATUS_PUBLIC:
            stats["status_check_failed"] += 1

    kept.sort(key=lambda post: post.get("published_at", ""), reverse=True)
    stats["total"] = len(kept)
    return kept, stats


def sync(feed_bytes: bytes, existing: list[dict], **kwargs) -> list[dict]:
    """Backward-compatible helper used by local callers and tests."""
    return sync_with_stats(feed_bytes, existing, **kwargs)[0]


def write_posts(posts: list[dict]) -> None:
    temp_file = POSTS_FILE.with_suffix(".json.tmp")
    temp_file.write_text(json.dumps(posts, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temp_file.replace(POSTS_FILE)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--fixture", type=Path, help="Read a local RSS fixture instead of fetching the configured URL")
    args = parser.parse_args()
    _, rss_url = read_blog_config()
    if not args.fixture and not rss_url:
        raise ValueError("Tistory RSS URL is empty; existing post data was left unchanged.")

    existing = json.loads(POSTS_FILE.read_text(encoding="utf-8"))
    if args.fixture:
        feed_bytes = args.fixture.read_bytes()
    else:
        request = Request(rss_url, headers={"User-Agent": "SiHyeonPaikWebsite/1.0 (+https://paiksihyeon.github.io/)"})
        with urlopen(request, timeout=30) as response:
            if response.status != 200:
                raise ValueError(f"RSS returned HTTP {response.status}; existing post data was left unchanged.")
            feed_bytes = response.read()

    updated, stats = sync_with_stats(feed_bytes, existing)
    if updated != existing:
        write_posts(updated)
    print(
        "RSS sync: "
        f"feed={len(parse_feed(feed_bytes).entries)}, added={stats['added']}, "
        f"updated={stats['updated']}, unchanged={stats['unchanged']}, "
        f"removed={stats['removed']}, retained={stats['retained']}, "
        f"status_checked={stats['status_checked']}, status_check_failed={stats['status_check_failed']}, "
        f"duplicates_removed={stats['duplicates_removed']}, total={stats['total']}"
    )
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:
        print(f"RSS sync failed; existing post data was preserved: {exc}", file=sys.stderr)
        sys.exit(1)
