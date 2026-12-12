"""Synchronize public Tistory RSS metadata into _data/posts.json safely."""

from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime
from email.utils import parsedate_to_datetime
from html import unescape
from html.parser import HTMLParser
from pathlib import Path
from urllib.request import Request, urlopen

import feedparser


ROOT = Path(__file__).resolve().parents[1]
BLOG_FILE = ROOT / "_data" / "blog.yml"
POSTS_FILE = ROOT / "_data" / "posts.json"
CATEGORIES = ("Paper Review", "Research Notes", "Technical Notes")
MAX_DESCRIPTION_LENGTH = 200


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


def truncate_description(value: str) -> str:
    if len(value) <= MAX_DESCRIPTION_LENGTH:
        return value
    return value[:MAX_DESCRIPTION_LENGTH].rstrip() + "…"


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
    description = truncate_description(first_text_paragraph(str(summary_source)))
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


def sync_with_stats(feed_bytes: bytes, existing: list[dict]) -> tuple[list[dict], dict[str, int]]:
    feed = parse_feed(feed_bytes)
    if not feed.entries:
        # A valid but empty feed cannot distinguish an empty blog from a transient feed issue.
        stats = {"added": 0, "updated": 0, "unchanged": 0, "removed": 0, "total": len(existing)}
        return existing, stats

    result = [dict(post) for post in existing]
    by_id = {post.get("id"): index for index, post in enumerate(result) if post.get("id")}
    by_url = {post.get("url"): index for index, post in enumerate(result) if post.get("url")}
    stats = {"added": 0, "updated": 0, "unchanged": 0, "removed": 0, "total": 0}

    for entry in feed.entries:
        identity = str(entry.get("id") or entry.get("link") or "").strip()
        url = str(entry.get("link") or "").strip()
        index = by_id.get(identity, by_url.get(url))
        if is_explicitly_nonpublic(entry):
            if index is not None:
                result.pop(index)
                stats["removed"] += 1
                by_id = {post.get("id"): i for i, post in enumerate(result) if post.get("id")}
                by_url = {post.get("url"): i for i, post in enumerate(result) if post.get("url")}
            continue

        post = normalize(entry)
        if not post:
            continue
        index = by_id.get(post["id"], by_url.get(post["url"]))
        if index is None:
            by_id[post["id"]] = len(result)
            by_url[post["url"]] = len(result)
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
            by_id[post["id"]] = index
            by_url[post["url"]] = index

    result.sort(key=lambda post: post.get("published_at", ""), reverse=True)
    stats["total"] = len(result)
    return result, stats


def sync(feed_bytes: bytes, existing: list[dict]) -> list[dict]:
    """Backward-compatible helper used by local callers and tests."""
    return sync_with_stats(feed_bytes, existing)[0]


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
        f"removed={stats['removed']}, total={stats['total']}"
    )
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:
        print(f"RSS sync failed; existing post data was preserved: {exc}", file=sys.stderr)
        sys.exit(1)
