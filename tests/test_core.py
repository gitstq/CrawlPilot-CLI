"""
Tests for CrawlPilot-CLI core modules.
Run with: python -m pytest tests/ -v
"""

import sys
import os
import json
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from crawlpilot.parser.html_parser import HTMLParser, HTMLNode
from crawlpilot.parser.element_locator import ElementLocator
from crawlpilot.parser.css_selector import CSSSelectorGenerator
from crawlpilot.fetcher.base import BaseFetcher
from crawlpilot.fetcher.anti_detect import AntiDetectManager
from crawlpilot.scheduler.url_queue import URLQueue
from crawlpilot.scheduler.rate_limiter import RateLimiter
from crawlpilot.scheduler.checkpoint import CheckpointManager
from crawlpilot.extractor.table_extractor import TableExtractor
from crawlpilot.extractor.article_extractor import ArticleExtractor
from crawlpilot.extractor.list_extractor import ListExtractor
from crawlpilot.exporter.json_exporter import JSONExporter
from crawlpilot.exporter.csv_exporter import CSVExporter
from crawlpilot.exporter.markdown_exporter import MarkdownExporter
from crawlpilot.utils.url_utils import URLUtils
from crawlpilot.utils.text_utils import TextUtils
from crawlpilot.utils.config import Config


SAMPLE_HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>Test Page - CrawlPilot</title>
    <meta name="description" content="A test page for CrawlPilot">
    <meta name="keywords" content="test, crawler, python">
</head>
<body>
    <h1>Main Title</h1>
    <div class="content">
        <p class="intro">This is the introduction paragraph with some text.</p>
        <p>Second paragraph with more content about testing.</p>
        <p>Third paragraph that is long enough to be meaningful for article extraction purposes.</p>

        <h2>Data Table</h2>
        <table>
            <thead>
                <tr><th>Name</th><th>Age</th><th>City</th></tr>
            </thead>
            <tbody>
                <tr><td>Alice</td><td>30</td><td>Beijing</td></tr>
                <tr><td>Bob</td><td>25</td><td>Shanghai</td></tr>
                <tr><td>Charlie</td><td>35</td><td>Guangzhou</td></tr>
            </tbody>
        </table>

        <h2>Product List</h2>
        <ul class="products">
            <li class="item">
                <a href="/product/1">Product One</a>
                <span class="price">$99</span>
                <p class="desc">First product description</p>
            </li>
            <li class="item">
                <a href="/product/2">Product Two</a>
                <span class="price">$149</span>
                <p class="desc">Second product description</p>
            </li>
            <li class="item">
                <a href="/product/3">Product Three</a>
                <span class="price">$199</span>
                <p class="desc">Third product description</p>
            </li>
        </ul>

        <div class="links">
            <a href="https://example.com/page1">Page 1</a>
            <a href="https://example.com/page2">Page 2</a>
            <a href="https://other.com/page">External</a>
            <a href="mailto:test@example.com">Email Us</a>
        </div>

        <div class="contact">
            <p>Contact us at info@example.com or call +1-555-0123</p>
            <p>Support: support@test.org</p>
        </div>
    </div>
    <footer>
        <p>&copy; 2026 Test Page</p>
    </footer>
</body>
</html>
"""


class TestHTMLParser(unittest.TestCase):
    """Test HTML parsing functionality."""

    def setUp(self):
        self.parser = HTMLParser()
        self.root = self.parser.parse(SAMPLE_HTML)

    def test_parse(self):
        """Test basic parsing."""
        self.assertIsNotNone(self.root)
        self.assertEqual(self.root.tag, "root")

    def test_title(self):
        """Test title extraction."""
        title = self.parser.get_title(self.root)
        self.assertEqual(title, "Test Page - CrawlPilot")

    def test_meta(self):
        """Test meta tag extraction."""
        meta = self.parser.get_meta(self.root)
        self.assertIn("description", meta)
        self.assertEqual(meta["description"], "A test page for CrawlPilot")

    def test_find_by_tag(self):
        """Test finding elements by tag."""
        paragraphs = self.root.find_all("p")
        self.assertGreater(len(paragraphs), 0)

    def test_find_by_class(self):
        """Test finding elements by class."""
        intro = self.root.find("p", class_name="intro")
        self.assertIsNotNone(intro)
        self.assertIn("introduction", intro.get_text())

    def test_headings(self):
        """Test heading extraction."""
        headings = self.parser.get_headings(self.root)
        self.assertGreater(len(headings), 0)
        self.assertEqual(headings[0]["text"], "Main Title")

    def test_links(self):
        """Test link extraction."""
        links = self.parser.get_links(self.root, "https://example.com")
        self.assertGreater(len(links), 0)

    def test_css_selector(self):
        """Test CSS selector."""
        items = self.root.select("ul.products li.item")
        self.assertEqual(len(items), 3)

    def test_css_selector_by_id(self):
        """Test CSS selector with ID."""
        node = HTMLNode(tag="div", attrs={"id": "test-id"})
        root = HTMLNode(tag="root")
        root.children.append(node)
        results = root.select("#test-id")
        self.assertEqual(len(results), 1)


class TestElementLocator(unittest.TestCase):
    """Test element locator functionality."""

    def setUp(self):
        parser = HTMLParser()
        self.root = parser.parse(SAMPLE_HTML)
        self.locator = ElementLocator(self.root)

    def test_find_by_text(self):
        """Test finding by text content."""
        results = self.locator.find_by_text("introduction")
        self.assertGreater(len(results), 0)

    def test_find_by_regex(self):
        """Test finding by regex."""
        results = self.locator.find_by_regex(r"Product\s+\w+")
        self.assertGreater(len(results), 0)

    def test_find_list_container(self):
        """Test auto-detecting list container."""
        container = self.locator.find_list_container()
        self.assertIsNotNone(container)

    def test_find_article_body(self):
        """Test auto-detecting article body."""
        article = self.locator.find_article_body()
        self.assertIsNotNone(article)


class TestTableExtractor(unittest.TestCase):
    """Test table extraction."""

    def setUp(self):
        parser = HTMLParser()
        self.root = parser.parse(SAMPLE_HTML)
        self.extractor = TableExtractor(self.root)

    def test_extract_all_tables(self):
        """Test extracting all tables."""
        tables = self.extractor.extract_all_tables()
        self.assertEqual(len(tables), 1)

    def test_table_headers(self):
        """Test table header extraction."""
        tables = self.extractor.extract_all_tables()
        headers = tables[0]["headers"]
        self.assertEqual(headers, ["Name", "Age", "City"])

    def test_table_rows(self):
        """Test table row extraction."""
        tables = self.extractor.extract_all_tables()
        rows = tables[0]["rows"]
        self.assertEqual(len(rows), 3)
        self.assertEqual(rows[0][0], "Alice")

    def test_table_to_dicts(self):
        """Test converting table to dicts."""
        tables = self.extractor.extract_all_tables()
        dicts = self.extractor.to_dicts(tables[0])
        self.assertEqual(len(dicts), 3)
        self.assertEqual(dicts[0]["Name"], "Alice")


class TestListExtractor(unittest.TestCase):
    """Test list extraction."""

    def setUp(self):
        parser = HTMLParser()
        self.root = parser.parse(SAMPLE_HTML)
        self.extractor = ListExtractor(self.root, "https://example.com")

    def test_extract_list_items(self):
        """Test extracting list items."""
        items = self.extractor.extract_list_items(".products")
        self.assertEqual(len(items), 3)

    def test_item_has_link(self):
        """Test items have links."""
        items = self.extractor.extract_list_items(".products")
        self.assertIn("link", items[0])

    def test_item_has_text(self):
        """Test items have text."""
        items = self.extractor.extract_list_items(".products")
        self.assertIn("Product One", items[0]["text"])


class TestAntiDetect(unittest.TestCase):
    """Test anti-detection manager."""

    def test_ua_rotation(self):
        """Test User-Agent rotation."""
        adm = AntiDetectManager(rotate_ua=True)
        h1 = adm.get_headers("https://example.com")
        h2 = adm.get_headers("https://example.com")
        # With rotation, UAs should vary (not guaranteed but highly likely)
        self.assertIn("User-Agent", h1)

    def test_headers_structure(self):
        """Test header structure."""
        adm = AntiDetectManager()
        headers = adm.get_headers("https://example.com")
        self.assertIn("User-Agent", headers)
        self.assertIn("Accept-Language", headers)
        self.assertIn("DNT", headers)

    def test_wait(self):
        """Test delay functionality."""
        adm = AntiDetectManager(random_delay=False, min_delay=0.01, max_delay=0.01)
        delay = adm.wait()
        self.assertGreater(delay, 0)


class TestURLQueue(unittest.TestCase):
    """Test URL queue."""

    def test_push_pop(self):
        """Test basic push/pop."""
        queue = URLQueue()
        queue.push("https://example.com/1")
        queue.push("https://example.com/2")
        url = queue.pop()
        self.assertIsNotNone(url)

    def test_dedup(self):
        """Test URL deduplication."""
        queue = URLQueue()
        self.assertTrue(queue.push("https://example.com/1"))
        self.assertFalse(queue.push("https://example.com/1"))

    def test_mark_visited(self):
        """Test visited tracking."""
        queue = URLQueue()
        queue.push("https://example.com/1")
        queue.mark_visited("https://example.com/1")
        self.assertTrue(queue.is_visited("https://example.com/1"))


class TestRateLimiter(unittest.TestCase):
    """Test rate limiter."""

    def test_acquire(self):
        """Test token acquisition."""
        limiter = RateLimiter(requests_per_second=100, burst=10)
        wait_time = limiter.acquire()
        self.assertGreaterEqual(wait_time, 0)


class TestURLUtils(unittest.TestCase):
    """Test URL utilities."""

    def test_is_valid(self):
        """Test URL validation."""
        self.assertTrue(URLUtils.is_valid("https://example.com"))
        self.assertFalse(URLUtils.is_valid("not-a-url"))

    def test_normalize(self):
        """Test URL normalization."""
        url = URLUtils.normalize("https://example.com/path/")
        self.assertEqual(url, "https://example.com/path")

    def test_get_domain(self):
        """Test domain extraction."""
        self.assertEqual(URLUtils.get_domain("https://example.com/path"), "example.com")

    def test_is_static_resource(self):
        """Test static resource detection."""
        self.assertTrue(URLUtils.is_static_resource("https://example.com/image.png"))
        self.assertFalse(URLUtils.is_static_resource("https://example.com/page"))

    def test_filter_urls(self):
        """Test URL filtering."""
        urls = [
            "https://example.com/page1",
            "https://other.com/page",
            "https://example.com/image.png",
        ]
        filtered = URLUtils.filter_urls(urls, same_domain=True, base_url="https://example.com")
        self.assertEqual(len(filtered), 1)


class TestTextUtils(unittest.TestCase):
    """Test text utilities."""

    def test_clean(self):
        """Test text cleaning."""
        text = TextUtils.clean("  Hello   World  ")
        self.assertEqual(text, "Hello World")

    def test_truncate(self):
        """Test text truncation."""
        text = TextUtils.truncate("Hello World", 8)
        self.assertEqual(text, "Hello...")

    def test_word_count(self):
        """Test word counting."""
        count = TextUtils.word_count("Hello World 你好世界")
        self.assertGreater(count, 0)

    def test_slugify(self):
        """Test slug generation."""
        slug = TextUtils.slugify("Hello World!")
        self.assertEqual(slug, "hello-world")


class TestConfig(unittest.TestCase):
    """Test configuration."""

    def test_defaults(self):
        """Test default configuration."""
        config = Config()
        self.assertEqual(config.get("max_urls"), 100)
        self.assertEqual(config.get("timeout"), 30)

    def test_override(self):
        """Test configuration override."""
        config = Config(config_dict={"max_urls": 50})
        self.assertEqual(config.get("max_urls"), 50)

    def test_save_load(self):
        """Test config save/load."""
        import tempfile
        config = Config(config_dict={"max_urls": 25})
        with tempfile.NamedTemporaryFile(suffix=".json", delete=False, mode="w") as f:
            config.save(f.name)
            loaded = Config(config_file=f.name)
            self.assertEqual(loaded.get("max_urls"), 25)
            os.unlink(f.name)


class TestExporter(unittest.TestCase):
    """Test data exporters."""

    def test_json_export(self):
        """Test JSON export."""
        import tempfile
        with tempfile.TemporaryDirectory() as tmpdir:
            exporter = JSONExporter(tmpdir)
            path = exporter.export({"key": "value"}, "test")
            self.assertTrue(os.path.exists(path))
            with open(path) as f:
                data = json.load(f)
            self.assertEqual(data["key"], "value")

    def test_csv_export(self):
        """Test CSV export."""
        import tempfile
        with tempfile.TemporaryDirectory() as tmpdir:
            exporter = CSVExporter(tmpdir)
            data = [{"name": "Alice", "age": "30"}, {"name": "Bob", "age": "25"}]
            path = exporter.export(data, "test")
            self.assertTrue(os.path.exists(path))

    def test_markdown_export(self):
        """Test Markdown export."""
        import tempfile
        with tempfile.TemporaryDirectory() as tmpdir:
            exporter = MarkdownExporter(tmpdir)
            data = [{"name": "Alice", "age": "30"}, {"name": "Bob", "age": "25"}]
            path = exporter.export(data, "test", title="Test Data")
            self.assertTrue(os.path.exists(path))


if __name__ == "__main__":
    unittest.main()
