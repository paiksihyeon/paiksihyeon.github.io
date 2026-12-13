import unittest
from unittest.mock import Mock, patch
from urllib.error import HTTPError
from io import BytesIO

from scripts.sync_tistory import (
    POST_STATUS_PUBLIC,
    POST_STATUS_UNAVAILABLE,
    POST_STATUS_UNKNOWN,
    TISTORY_UNAVAILABLE_MARKERS,
    check_post_status,
    classify_post_response,
    sync,
    sync_with_stats,
)

BLOG = "https://sihyeon912.tistory.com"
ERROR_PAGE = (
    '<!doctype html><html><head><title>TISTORY</title></head><body>'
    '<div class="content_error"><div class="error_tistory">'
    '<strong class="tit_error tit_error_type2">'
    + TISTORY_UNAVAILABLE_MARKERS[0].replace("페이지", "<span><br></span>페이지")
    + '</strong></div></div></body></html>'
).encode("utf-8")


def rss(*items: str) -> bytes:
    return ('<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel>'
            + ''.join(items) + '</channel></rss>').encode('utf-8')


def item(guid: str, path: str, title: str, category: str, description: str = "Short", date: str = "Thu, 06 Mar 2025 10:00:00 +0000") -> str:
    identity = guid if guid.startswith("http") else f"{BLOG}{path}"
    return (f'<item><guid>{identity}</guid><link>{BLOG}{path}</link><title>{title}</title>'
            f'<category>{category}</category><description><![CDATA[<p>{description}</p>]]></description>'
            f'<pubDate>{date}</pubDate></item>')


def existing_post(number: str, category: str = "Research Notes", **extra) -> dict:
    return {
        "id": f"{BLOG}/{number}", "url": f"{BLOG}/{number}", "title": f"Post {number}",
        "description": "Existing summary", "category": category,
        "published_at": "2025-01-01T00:00:00+00:00", **extra,
    }


class TistorySyncTests(unittest.TestCase):
    def test_add_update_and_keep_missing_history(self):
        existing = [
            existing_post("old", "AI Trends"),
            existing_post("updated", "AI Trends", title="Original", description=""),
        ]
        data = rss(
            item("updated", "/updated", "Revised", "AI Trends", "New <b>description</b>"),
            item("new", "/new", "[Paper Review] Example", "Paper Review/Computer Vision"),
        )
        checker = Mock(return_value=POST_STATUS_PUBLIC)
        result = sync(data, existing, status_checker=checker, request_interval=0)
        self.assertEqual(len(result), 3)
        new_post = next(post for post in result if post["id"] == f"{BLOG}/new")
        revised_post = next(post for post in result if post["id"] == f"{BLOG}/updated")
        self.assertEqual(new_post["category"], "Paper Review")
        self.assertEqual(new_post["title"], "Example")
        self.assertEqual(revised_post["title"], "Revised")
        self.assertEqual(revised_post["description"], "New description")
        self.assertEqual(revised_post["category"], "AI Trends")
        self.assertTrue(any(post["id"] == f"{BLOG}/old" and post["category"] == "AI Trends" for post in result))
        self.assertEqual(checker.call_count, 1)
        self.assertEqual(sync(data, result, status_checker=Mock(return_value=POST_STATUS_PUBLIC), request_interval=0), result)

    def test_title_summary_and_category_changes_update_existing_post(self):
        old = existing_post("changed", "Paper Review", title="Old title", description="Old summary")
        data = rss(item("changed", "/changed", "[AI Trends] Updated title", "AI Trends", "Updated first paragraph."))
        result, stats = sync_with_stats(data, [old], status_checker=Mock(), request_interval=0)
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["title"], "Updated title")
        self.assertEqual(result[0]["description"], "Updated first paragraph.")
        self.assertEqual(result[0]["category"], "AI Trends")
        self.assertEqual(result[0]["url"], old["url"])
        self.assertEqual(stats["updated"], 1)

    def test_ai_trends_category_and_title_prefix(self):
        data = rss(item("trend", "/trend", "[AI Trends] New model launch", "AI Trends/Model Launches", "Coverage of a new AI model."))
        result = sync(data, [], status_checker=Mock(), request_interval=0)
        self.assertEqual(result[0]["category"], "AI Trends")
        self.assertEqual(result[0]["title"], "New model launch")
        self.assertEqual(result[0]["description"], "Coverage of a new AI model.")

    def test_first_paragraph_is_kept_in_full_without_translation(self):
        paragraph = ("PatchCore reviews patch features, memory bank construction, and nearest-neighbor scoring for unsupervised industrial anomaly detection. " + "Further source wording. " * 12).strip()
        xml = rss(item("full", "/full", "PatchCore", "Paper Review", paragraph).replace(
            f"<p>{paragraph}</p>", f"<p>{paragraph}</p><p>This later paragraph must not be included.</p>"))
        result = sync(xml, [], status_checker=Mock(), request_interval=0)
        self.assertEqual(result[0]["description"], paragraph)
        self.assertGreater(len(result[0]["description"]), 200)
        self.assertNotIn("later paragraph", result[0]["description"])

    def test_unknown_category_is_not_guessed(self):
        data = rss(item("x", "/x", "Unmapped Category: Keep this prefix", "Unmapped Child"))
        result = sync(data, [], status_checker=Mock(), request_interval=0)
        self.assertEqual(result[0]["category"], "")
        self.assertEqual(result[0]["title"], "Unmapped Category: Keep this prefix")

    def test_status_stats_and_invalid_rss(self):
        data = rss(item("x", "/x", "One", "Research Notes"))
        posts, stats = sync_with_stats(data, [], status_checker=Mock(), request_interval=0)
        self.assertEqual(stats["added"], 1)
        self.assertEqual(stats["total"], len(posts))
        with self.assertRaises(ValueError):
            sync(b'<html>not a feed</html>', [], status_checker=Mock(), request_interval=0)

    def test_explicit_private_entry_is_removed_and_old_public_post_is_kept(self):
        existing = [existing_post("private"), existing_post("old")]
        data = rss('<item><guid>https://sihyeon912.tistory.com/private</guid>'
                   '<link>https://sihyeon912.tistory.com/private</link><title>Private</title>'
                   '<status>private</status></item>')
        checker = Mock(return_value=POST_STATUS_PUBLIC)
        result, stats = sync_with_stats(data, existing, status_checker=checker, request_interval=0)
        self.assertEqual([post["id"] for post in result], [f"{BLOG}/old"])
        self.assertEqual(stats["removed"], 1)
        self.assertEqual(stats["retained"], 1)

    def test_empty_feed_preserves_all_without_probing(self):
        existing = [existing_post("old")]
        checker = Mock(side_effect=AssertionError("empty RSS must not probe or delete"))
        result, stats = sync_with_stats(b'<rss version="2.0"><channel/></rss>', existing, status_checker=checker)
        self.assertEqual(result, existing)
        self.assertEqual(stats["retained"], 1)
        checker.assert_not_called()

    def test_rss_omission_removes_only_tistory_error_page(self):
        data = rss(item("live", "/live", "Live", "Paper Review"))
        existing = [existing_post("live"), existing_post("deleted")]
        checker = Mock(return_value=POST_STATUS_UNAVAILABLE)
        result, stats = sync_with_stats(data, existing, status_checker=checker, request_interval=0)
        self.assertEqual([post["id"] for post in result], [f"{BLOG}/live"])
        self.assertEqual(stats["status_checked"], 1)
        self.assertEqual(stats["removed"], 1)
        self.assertEqual(stats["retained"], 0)

    def test_http_200_tistory_error_page_is_unavailable(self):
        result = classify_post_response(f"{BLOG}/1", 200, f"{BLOG}/1", ERROR_PAGE)
        self.assertEqual(result, POST_STATUS_UNAVAILABLE)

    def test_http_404_and_403_tistory_error_pages_are_unavailable(self):
        for status in (403, 404, 410):
            with self.subTest(status=status):
                self.assertEqual(classify_post_response(f"{BLOG}/1", status, f"{BLOG}/1", ERROR_PAGE), POST_STATUS_UNAVAILABLE)

    def test_public_article_requires_article_and_matching_tistory_canonical_url(self):
        body = (f'<html><head><meta property="og:url" content="{BLOG}/2"></head>'
                '<body><article class="entry"><p>Public content</p></article></body></html>').encode()
        self.assertEqual(classify_post_response(f"{BLOG}/2", 200, f"{BLOG}/2", body), POST_STATUS_PUBLIC)
        wrong_body = (f'<html><head><meta property="og:url" content="{BLOG}/"></head>'
                      '<body><article class="entry"><p>Home page</p></article></body></html>').encode()
        self.assertEqual(classify_post_response(f"{BLOG}/2", 200, f"{BLOG}/", wrong_body), POST_STATUS_UNKNOWN)

    def test_wrong_redirect_is_unknown_and_never_removes(self):
        result = classify_post_response(f"{BLOG}/1", 200, "https://www.tistory.com/auth/login/", ERROR_PAGE)
        self.assertEqual(result, POST_STATUS_UNKNOWN)

    def test_server_error_and_rate_limit_preserve_post_even_with_error_body(self):
        for status in (429, 500, 502, 503):
            with self.subTest(status=status):
                self.assertEqual(classify_post_response(f"{BLOG}/1", status, f"{BLOG}/1", ERROR_PAGE), POST_STATUS_UNKNOWN)

    def test_private_specific_tistory_error_marker_is_unavailable(self):
        private_page = ERROR_PAGE.replace(TISTORY_UNAVAILABLE_MARKERS[0].encode(), TISTORY_UNAVAILABLE_MARKERS[2].encode())
        self.assertEqual(classify_post_response(f"{BLOG}/private", 403, f"{BLOG}/private", private_page), POST_STATUS_UNAVAILABLE)

    def test_missing_post_checks_are_spaced_and_failures_are_counted(self):
        data = rss(item("live", "/live", "Live", "Paper Review"))
        old = [existing_post("a"), existing_post("b"), existing_post("c")]
        with patch("scripts.sync_tistory.time.sleep") as sleep:
            result, stats = sync_with_stats(data, old, status_checker=Mock(return_value=POST_STATUS_PUBLIC), request_interval=0.75)
        self.assertEqual(len(result), 4)
        self.assertEqual(stats["status_checked"], 3)
        self.assertEqual(stats["retained"], 3)
        self.assertEqual(stats["status_check_failed"], 0)
        self.assertEqual(sleep.call_count, 2)
        self.assertTrue(all(call.args[0] <= 0.75 for call in sleep.call_args_list))

    def test_timeout_and_network_error_are_unknown(self):
        with patch("scripts.sync_tistory.urlopen", side_effect=TimeoutError("timed out")):
            self.assertEqual(check_post_status(f"{BLOG}/1"), POST_STATUS_UNKNOWN)
        with patch("scripts.sync_tistory.urlopen", side_effect=OSError("network down")):
            self.assertEqual(check_post_status(f"{BLOG}/1"), POST_STATUS_UNKNOWN)

    def test_http_error_body_is_inspected(self):
        error = HTTPError(f"{BLOG}/1", 404, "Not Found", {}, BytesIO(ERROR_PAGE))
        with patch("scripts.sync_tistory.urlopen", side_effect=error):
            self.assertEqual(check_post_status(f"{BLOG}/1"), POST_STATUS_UNAVAILABLE)

    def test_republished_post_is_added_again(self):
        data = rss(item("republished", "/republished", "Returned", "Research Notes"))
        result = sync(data, [], status_checker=Mock(), request_interval=0)
        self.assertEqual([post["id"] for post in result], [f"{BLOG}/republished"])

    def test_duplicate_existing_and_rss_entries_do_not_duplicate_posts(self):
        post = existing_post("dup")
        data = rss(item("dup", "/dup", "Duplicate", "Research Notes"), item("dup", "/dup", "Duplicate", "Research Notes"))
        result, stats = sync_with_stats(data, [post, dict(post)], status_checker=Mock(), request_interval=0)
        self.assertEqual(len(result), 1)
        self.assertEqual(stats["duplicates_removed"], 1)


if __name__ == "__main__":
    unittest.main()
