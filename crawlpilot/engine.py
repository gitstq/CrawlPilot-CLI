"""
CrawlEngine - Core orchestration engine that ties all modules together.
"""

import os
import time
import json
from typing import Optional, Dict, Any, List

from .fetcher.smart import SmartFetcher
from .parser.html_parser import HTMLParser
from .parser.element_locator import ElementLocator
from .parser.css_selector import CSSSelectorGenerator
from .extractor.content_extractor import ContentExtractor
from .extractor.table_extractor import TableExtractor
from .extractor.article_extractor import ArticleExtractor
from .extractor.list_extractor import ListExtractor
from .exporter.json_exporter import JSONExporter
from .exporter.csv_exporter import CSVExporter
from .exporter.markdown_exporter import MarkdownExporter
from .scheduler.task_scheduler import TaskScheduler
from .tui.dashboard import Dashboard
from .utils.config import Config
from .utils.logger import Logger
from .utils.url_utils import URLUtils
from .utils.text_utils import TextUtils


class CrawlEngine:
    """Core crawl orchestration engine."""

    def __init__(self, config: Config, logger: Optional[Logger] = None,
                 quiet: bool = False):
        """Initialize crawl engine.

        Args:
            config: Configuration object.
            logger: Logger instance.
            quiet: Suppress TUI output.
        """
        self.config = config
        self.logger = logger or Logger(level=config.get("log_level", "INFO"))
        self.quiet = quiet

        # Initialize components
        self.fetcher = SmartFetcher(
            timeout=config.get("timeout", 30),
            max_retries=config.get("max_retries", 3),
            proxy=config.get("proxy"),
            anti_detect=config.get("anti_detect", True),
            min_delay=config.get("min_delay", 0.5),
            max_delay=config.get("max_delay", 3.0),
        )

        self.parser = HTMLParser()
        self.dashboard = Dashboard(
            theme=config.get("theme", "dark"),
            show_progress=not quiet,
        )

        self.output_dir = config.get("output_dir", "./crawl_output")
        self.output_format = config.get("output_format", "json")

    def extract(self, url: str) -> Dict[str, Any]:
        """Extract all content from a single page.

        Args:
            url: Target URL.

        Returns:
            Extraction result dict.
        """
        self.logger.info(f"Extracting content from: {url}")
        self.dashboard.print_banner()

        # Fetch page
        page = self.fetcher.fetch_page(url)
        if page.get("error"):
            self.logger.error(f"Failed to fetch {url}: {page['error']}")
            return {"error": page["error"], "url": url}

        # Parse HTML
        root = self.parser.parse(page["text"])

        # Extract all content
        results = {}
        output_files = []

        # Page info
        extractor = ContentExtractor(root, url)
        page_info = extractor.extract_page_info()
        results["page_info"] = {
            "title": page_info["title"],
            "url": url,
            "status_code": page["status_code"],
            "size": page["size"],
        }

        # Tables
        if self.config.get("extract_tables", True):
            table_ext = TableExtractor(root)
            tables = table_ext.extract_all_tables()
            if tables:
                results["tables"] = tables
                for i, table in enumerate(tables):
                    table_dicts = table_ext.to_dicts(table)
                    fname = self._export(table_dicts, f"table_{i}")
                    output_files.append(fname)
                    self.dashboard.print_extracted(f"table {i}", len(table_dicts))

        # Article
        if self.config.get("extract_articles", True):
            article_ext = ArticleExtractor(root, url)
            article = article_ext.extract_article()
            if article.get("content"):
                results["article"] = article
                fname = self._export(article, "article")
                output_files.append(fname)
                self.dashboard.print_extracted("article paragraphs", article["word_count"])

        # Lists
        if self.config.get("extract_lists", True):
            list_ext = ListExtractor(root, url)
            lists = list_ext.extract_all_lists()
            if lists:
                results["lists"] = lists
                for i, lst in enumerate(lists):
                    fname = self._export(lst["items"], f"list_{i}")
                    output_files.append(fname)
                    self.dashboard.print_extracted(f"list {i} items", lst["item_count"])

        # Links
        if self.config.get("extract_links", True):
            links = extractor.extract_links(unique=True)
            if links:
                results["links"] = links
                fname = self._export(links, "links")
                output_files.append(fname)
                self.dashboard.print_extracted("links", len(links))

        # Images
        if self.config.get("extract_images", True):
            images = extractor.extract_links()  # Already includes images
            images = page_info["images"]
            if images:
                results["images"] = images
                fname = self._export(images, "images")
                output_files.append(fname)
                self.dashboard.print_extracted("images", len(images))

        # Emails
        if self.config.get("extract_emails", False):
            emails = extractor.extract_emails()
            if emails:
                results["emails"] = emails
                fname = self._export(emails, "emails")
                output_files.append(fname)
                self.dashboard.print_extracted("emails", len(emails))

        # Phones
        if self.config.get("extract_phones", False):
            phones = extractor.extract_phone_numbers()
            if phones:
                results["phones"] = phones
                fname = self._export(phones, "phones")
                output_files.append(fname)
                self.dashboard.print_extracted("phones", len(phones))

        results["output_files"] = output_files
        results["stats"] = self.fetcher.stats

        return results

    def crawl(self, url: str) -> Dict[str, Any]:
        """Full crawl mode - follow links and extract content from multiple pages.

        Args:
            url: Seed URL.

        Returns:
            Crawl result dict.
        """
        self.dashboard.print_banner()

        # Initialize scheduler
        scheduler = TaskScheduler(
            max_urls=self.config.get("max_urls", 100),
            max_depth=self.config.get("max_depth", 3),
            same_domain=self.config.get("same_domain", True),
            requests_per_second=self.config.get("requests_per_second", 2.0),
        )

        # Check for resume
        if self.config.get("resume", False):
            if scheduler.load_checkpoint():
                self.logger.info("Resuming from checkpoint")

        # Start crawl
        scheduler.start([url])
        self.dashboard.print_start([url], self.config.to_dict())

        all_results = []
        output_files = []

        while not scheduler.is_done:
            next_url = scheduler.get_next_url()
            if not next_url:
                break

            scheduler.wait_for_rate_limit()

            # Fetch page
            page = self.fetcher.fetch_page(next_url)
            if page.get("error"):
                scheduler.record_error(next_url, page["error"])
                self.dashboard.print_error(next_url, page["error"])
                continue

            # Parse and extract
            root = self.parser.parse(page["text"])
            extractor = ContentExtractor(root, next_url)

            result = {
                "url": next_url,
                "title": self.parser.get_title(root),
                "status_code": page["status_code"],
                "size": page["size"],
                "elapsed": page["elapsed"],
            }

            # Extract tables
            if self.config.get("extract_tables", True):
                table_ext = TableExtractor(root)
                tables = table_ext.extract_all_tables()
                if tables:
                    result["tables"] = len(tables)

            # Extract article
            if self.config.get("extract_articles", True):
                article_ext = ArticleExtractor(root, next_url)
                article = article_ext.extract_article()
                if article.get("content"):
                    result["article"] = {
                        "title": article["title"],
                        "word_count": article["word_count"],
                        "summary": article["summary"],
                    }

            # Extract links for further crawling
            if self.config.get("same_domain", True):
                links = extractor.extract_links(domain_only=True, unique=True)
            else:
                links = extractor.extract_links(unique=True)

            for link in links:
                abs_url = link.get("absolute_url", link["href"])
                if abs_url and URLUtils.is_valid(abs_url):
                    scheduler.add_url(abs_url)

            scheduler.record_result(next_url, result)
            all_results.append(result)
            self.dashboard.print_result(next_url, page["status_code"], page["size"], page["elapsed"])
            self.dashboard.update(scheduler.stats, next_url)

            # Save checkpoint periodically
            if scheduler.crawled_count % 10 == 0 and self.config.get("checkpoint", True):
                scheduler.save_checkpoint()

        self.dashboard.finish()
        self.dashboard.print_summary(scheduler.stats)

        # Export results
        if all_results:
            fname = self._export(all_results, "crawl_results")
            output_files.append(fname)

        return {
            "total_crawled": scheduler.crawled_count,
            "results": all_results,
            "output_files": output_files,
            "stats": scheduler.stats,
        }

    def extract_article(self, url: str) -> Dict[str, Any]:
        """Extract article content from a page.

        Args:
            url: Target URL.

        Returns:
            Article extraction result.
        """
        self.dashboard.print_banner()
        self.logger.info(f"Extracting article from: {url}")

        page = self.fetcher.fetch_page(url)
        if page.get("error"):
            return {"error": page["error"], "url": url}

        root = self.parser.parse(page["text"])
        article_ext = ArticleExtractor(root, url)
        article = article_ext.extract_article()

        output_files = []
        if article.get("content"):
            fname = self._export(article, "article")
            output_files.append(fname)
            print(f"\n📝 Article: {article.get('title', 'N/A')}")
            print(f"   Author: {article.get('author', 'N/A')}")
            print(f"   Date: {article.get('publish_date', 'N/A')}")
            print(f"   Words: {article.get('word_count', 0)}")
            print(f"   Reading time: ~{article.get('reading_time', 0)} min")
            print(f"   Summary: {TextUtils.truncate(article.get('summary', ''), 200)}")

        return {"article": article, "output_files": output_files}

    def extract_table(self, url: str, table_index: int = 0) -> Dict[str, Any]:
        """Extract table data from a page.

        Args:
            url: Target URL.
            table_index: Table index to extract.

        Returns:
            Table extraction result.
        """
        self.dashboard.print_banner()
        self.logger.info(f"Extracting table {table_index} from: {url}")

        page = self.fetcher.fetch_page(url)
        if page.get("error"):
            return {"error": page["error"], "url": url}

        root = self.parser.parse(page["text"])
        table_ext = TableExtractor(root)

        if table_index == -1:
            # Extract all tables
            tables = table_ext.extract_all_tables()
            output_files = []
            for i, table in enumerate(tables):
                table_dicts = table_ext.to_dicts(table)
                fname = self._export(table_dicts, f"table_{i}")
                output_files.append(fname)
                print(f"  📊 Table {i}: {table['row_count']} rows × {table['col_count']} cols")
            return {"tables": tables, "output_files": output_files}
        else:
            table = table_ext.extract_table_by_index(table_index)
            if not table:
                return {"error": f"Table {table_index} not found", "url": url}

            table_dicts = table_ext.to_dicts(table)
            fname = self._export(table_dicts, f"table_{table_index}")

            print(f"\n📊 Table {table_index}:")
            print(f"   Rows: {table['row_count']}")
            print(f"   Columns: {table['col_count']}")
            if table.get("caption"):
                print(f"   Caption: {table['caption']}")
            if table["headers"]:
                print(f"   Headers: {', '.join(table['headers'][:10])}")

            return {"table": table, "data": table_dicts, "output_files": [fname]}

    def extract_list(self, url: str, container_selector: Optional[str] = None) -> Dict[str, Any]:
        """Extract list items from a page.

        Args:
            url: Target URL.
            container_selector: Optional CSS selector for list container.

        Returns:
            List extraction result.
        """
        self.dashboard.print_banner()
        self.logger.info(f"Extracting list from: {url}")

        page = self.fetcher.fetch_page(url)
        if page.get("error"):
            return {"error": page["error"], "url": url}

        root = self.parser.parse(page["text"])
        list_ext = ListExtractor(root, url)
        items = list_ext.extract_list_items(container_selector)

        output_files = []
        if items:
            fname = self._export(items, "list_items")
            output_files.append(fname)
            print(f"\n📋 Extracted {len(items)} list items:")
            for item in items[:5]:
                text = TextUtils.truncate(item.get("text", ""), 60)
                print(f"  • {text}")
            if len(items) > 5:
                print(f"  ... and {len(items) - 5} more")

        return {"items": items, "count": len(items), "output_files": output_files}

    def extract_by_selector(self, url: str, selector: str) -> Dict[str, Any]:
        """Extract elements by CSS selector.

        Args:
            url: Target URL.
            selector: CSS selector.

        Returns:
            Selector extraction result.
        """
        self.dashboard.print_banner()
        self.logger.info(f"Extracting by selector '{selector}' from: {url}")

        page = self.fetcher.fetch_page(url)
        if page.get("error"):
            return {"error": page["error"], "url": url}

        root = self.parser.parse(page["text"])
        extractor = ContentExtractor(root, url)
        elements = extractor.extract_by_selector(selector)

        output_files = []
        if elements:
            fname = self._export(elements, "selector_results")
            output_files.append(fname)
            print(f"\n🔍 Found {len(elements)} elements matching '{selector}':")
            for elem in elements[:10]:
                text = TextUtils.truncate(elem.get("text", ""), 60)
                print(f"  <{elem['tag']}> {text}")
            if len(elements) > 10:
                print(f"  ... and {len(elements) - 10} more")

        return {"elements": elements, "count": len(elements), "output_files": output_files}

    def get_page_info(self, url: str) -> Dict[str, Any]:
        """Get basic page information.

        Args:
            url: Target URL.

        Returns:
            Page info dict.
        """
        self.dashboard.print_banner()
        self.logger.info(f"Getting page info: {url}")

        page = self.fetcher.fetch_page(url)
        if page.get("error"):
            return {"error": page["error"], "url": url}

        root = self.parser.parse(page["text"])
        extractor = ContentExtractor(root, url)
        info = extractor.extract_page_info()

        print(f"\n📄 Page Info:")
        print(f"  Title: {info['title']}")
        print(f"  URL: {url}")
        print(f"  Status: {page['status_code']}")
        print(f"  Size: {page['size']} bytes")

        meta = info.get("meta", {})
        if meta.get("description"):
            print(f"  Description: {TextUtils.truncate(meta['description'], 100)}")
        if meta.get("keywords"):
            print(f"  Keywords: {meta['keywords']}")

        print(f"  Links: {len(info['links'])}")
        print(f"  Images: {len(info['images'])}")
        print(f"  Headings: {len(info['headings'])}")

        return {"page_info": info, "url": url, "status": page["status_code"]}

    def save_checkpoint(self):
        """Save current state checkpoint."""
        checkpoint_dir = self.config.get("checkpoint_dir", ".crawlpilot_checkpoints")
        os.makedirs(checkpoint_dir, exist_ok=True)

    def _export(self, data: Any, filename: str) -> str:
        """Export data in configured format.

        Args:
            data: Data to export.
            filename: Base filename.

        Returns:
            Path to exported file.
        """
        fmt = self.output_format
        if fmt == "json":
            exporter = JSONExporter(self.output_dir)
        elif fmt == "csv":
            exporter = CSVExporter(self.output_dir)
        elif fmt in ("markdown", "md"):
            exporter = MarkdownExporter(self.output_dir)
        else:
            exporter = JSONExporter(self.output_dir)

        return exporter.export(data, filename)
