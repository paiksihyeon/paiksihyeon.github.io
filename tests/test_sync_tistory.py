import unittest

from scripts.sync_tistory import sync, sync_with_stats


class TistorySyncTests(unittest.TestCase):
    def test_add_update_and_keep_missing_history(self):
        existing = [
            {"id": "old", "url": "https://example.com/old", "title": "Old", "description": "", "category": "AI Trends", "published_at": "2025-01-01T00:00:00+00:00"},
            {"id": "updated", "url": "https://example.com/updated", "title": "Original", "description": "", "category": "AI Trends", "published_at": "2025-02-01T00:00:00+00:00"},
        ]
        rss = b'''<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0"><channel><title>Example</title>
<item><guid>updated</guid><link>https://example.com/updated</link><title>Revised</title><category>AI Trends</category><description><![CDATA[<p>New <b>description</b></p><script>ignored text</script><p>Second paragraph</p>]]></description><pubDate>Wed, 05 Mar 2025 10:00:00 +0000</pubDate></item>
<item><guid>new</guid><link>https://example.com/new</link><title>[Paper Review] Example</title><category>Paper Review/Computer Vision</category><description>Short note</description><pubDate>Thu, 06 Mar 2025 10:00:00 +0000</pubDate></item>
</channel></rss>'''
        result = sync(rss, existing)
        self.assertEqual(len(result), 3)
        self.assertEqual(result[0]["id"], "new")
        self.assertEqual(result[0]["category"], "Paper Review")
        self.assertEqual(result[1]["title"], "Revised")
        self.assertEqual(result[1]["description"], "New description")
        self.assertEqual(result[0]["title"], "Example")
        self.assertTrue(any(post["id"] == "old" and post["category"] == "AI Trends" for post in result))
        self.assertEqual(result[1]["category"], "AI Trends")
        self.assertEqual(sync(rss, result), result)

    def test_ai_trends_category_and_title_prefix(self):
        rss = b'''<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0"><channel><item><guid>trend</guid><link>https://example.com/trend</link>
<title>[AI Trends] New model launch</title><category>AI Trends/Model Launches</category>
<description><![CDATA[<p>Coverage of a new AI model.</p>]]></description>
<pubDate>Thu, 06 Mar 2025 10:00:00 +0000</pubDate></item></channel></rss>'''
        result = sync(rss, [])
        self.assertEqual(result[0]["category"], "AI Trends")
        self.assertEqual(result[0]["title"], "New model launch")
        self.assertEqual(result[0]["description"], "Coverage of a new AI model.")

    def test_unknown_category_is_not_guessed_and_description_uses_first_paragraph(self):
        rss = b'''<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0"><channel><item><guid>x</guid><link>https://example.com/x</link>
<title>Unmapped Category: Keep this prefix</title>
<category>Unmapped Child</category>
<description><![CDATA[<style>.x{display:none}</style><div class="advert">Ad copy</div><p>First &amp; useful text</p><p>Later text</p>]]></description>
<pubDate>Thu, 06 Mar 2025 10:00:00 +0000</pubDate></item></channel></rss>'''
        result = sync(rss, [])
        self.assertEqual(result[0]["category"], "")
        self.assertEqual(result[0]["title"], "Unmapped Category: Keep this prefix")
        self.assertEqual(result[0]["description"], "First & useful text")

    def test_first_paragraph_is_kept_in_full_without_translation(self):
        paragraph = ("PatchCore reviews patch features, memory bank construction, and nearest-neighbor scoring for unsupervised industrial anomaly detection. " + "Further source wording. " * 12).strip()
        rss = f'''<?xml version="1.0"?><rss version="2.0"><channel><item><guid>full</guid>
<link>https://example.com/full</link><title>PatchCore</title><category>Paper Review</category>
<description><![CDATA[<p>{paragraph}</p><p>This later paragraph must not be included.</p>]]></description>
<pubDate>Thu, 06 Mar 2025 10:00:00 +0000</pubDate></item></channel></rss>'''.encode()
        result = sync(rss, [])
        self.assertEqual(result[0]["description"], paragraph)
        self.assertGreater(len(result[0]["description"]), 200)
        self.assertNotIn("later paragraph", result[0]["description"])

    def test_sync_reports_additions_and_invalid_feed_raises(self):
        rss = b'''<?xml version="1.0"?><rss version="2.0"><channel><item><guid>x</guid>
<link>https://example.com/x</link><title>One</title><category>Research Notes</category>
<description>Short</description><pubDate>Thu, 06 Mar 2025 10:00:00 +0000</pubDate>
</item></channel></rss>'''
        posts, stats = sync_with_stats(rss, [])
        self.assertEqual(stats["added"], 1)
        self.assertEqual(stats["total"], len(posts))
        with self.assertRaises(ValueError):
            sync(b'<html>not a feed</html>', [])

    def test_explicit_private_entry_is_removed_but_missing_history_is_kept(self):
        existing = [
            {"id": "private", "url": "https://example.com/private", "title": "Private"},
            {"id": "missing", "url": "https://example.com/missing", "title": "Not in feed"},
        ]
        rss = b'''<?xml version="1.0"?><rss version="2.0"><channel><item><guid>private</guid>
<link>https://example.com/private</link><title>Private</title><status>private</status>
</item></channel></rss>'''
        result, stats = sync_with_stats(rss, existing)
        self.assertEqual([post["id"] for post in result], ["missing"])
        self.assertEqual(stats["removed"], 1)

    def test_empty_feed_preserves_existing(self):
        existing = [{"id": "old", "url": "https://example.com/old"}]
        self.assertEqual(sync(b'<rss version="2.0"><channel/></rss>', existing), existing)


if __name__ == "__main__":
    unittest.main()
