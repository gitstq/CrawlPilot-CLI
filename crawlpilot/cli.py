#!/usr/bin/env python3
"""
CrawlPilot-CLI - Main CLI entry point.
Lightweight Terminal Adaptive Intelligent Web Crawling Engine.

Usage:
    crawlpilot <url> [options]
    crawlpilot --list <url> [options]
    crawlpilot --article <url> [options]
    crawlpilot --table <url> [options]
    crawlpilot --extract <url> --selector <css> [options]
"""

import sys
import os
import argparse
import json

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from crawlpilot import __version__
from crawlpilot.engine import CrawlEngine
from crawlpilot.utils.config import Config
from crawlpilot.utils.logger import Logger


def create_parser() -> argparse.ArgumentParser:
    """Create CLI argument parser."""
    parser = argparse.ArgumentParser(
        prog="crawlpilot",
        description="🚀 CrawlPilot-CLI - Lightweight Terminal Adaptive Intelligent Web Crawling Engine",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  crawlpilot https://example.com
  crawlpilot https://example.com --max-urls 50 --output-dir ./results
  crawlpilot https://example.com --list --format csv
  crawlpilot https://example.com --article --format markdown
  crawlpilot https://example.com --table --table-index 0
  crawlpilot https://example.com --extract --selector ".article-content"
  crawlpilot https://example.com --crawl --max-depth 2 --same-domain
        """,
    )

    parser.add_argument("url", nargs="?", help="Target URL to crawl")
    parser.add_argument("-v", "--version", action="version", version=f"CrawlPilot-CLI v{__version__}")

    # Mode flags
    mode_group = parser.add_argument_group("Mode Selection")
    mode_group.add_argument("--crawl", action="store_true", help="Full crawl mode (follow links)")
    mode_group.add_argument("--list", action="store_true", help="Extract list items")
    mode_group.add_argument("--article", action="store_true", help="Extract article content")
    mode_group.add_argument("--table", action="store_true", help="Extract table data")
    mode_group.add_argument("--extract", action="store_true", help="Extract by CSS selector")
    mode_group.add_argument("--info", action="store_true", help="Extract page info only")

    # Crawl options
    crawl_group = parser.add_argument_group("Crawl Options")
    crawl_group.add_argument("--max-urls", type=int, default=100, help="Max URLs to crawl (default: 100)")
    crawl_group.add_argument("--max-depth", type=int, default=3, help="Max crawl depth (default: 3)")
    crawl_group.add_argument("--same-domain", action="store_true", default=True, help="Restrict to same domain")
    crawl_group.add_argument("--cross-domain", action="store_true", help="Allow cross-domain crawling")
    crawl_group.add_argument("--delay", type=float, default=1.0, help="Delay between requests in seconds")
    crawl_group.add_argument("--rate-limit", type=float, default=2.0, help="Max requests per second")

    # Network options
    net_group = parser.add_argument_group("Network Options")
    net_group.add_argument("--timeout", type=int, default=30, help="Request timeout in seconds")
    net_group.add_argument("--retries", type=int, default=3, help="Max retry attempts")
    net_group.add_argument("--proxy", type=str, default=None, help="Proxy URL (http://host:port)")
    net_group.add_argument("--no-anti-detect", action="store_true", help="Disable anti-detection")

    # Extraction options
    ext_group = parser.add_argument_group("Extraction Options")
    ext_group.add_argument("--selector", type=str, default=None, help="CSS selector for extraction")
    ext_group.add_argument("--table-index", type=int, default=0, help="Table index to extract")
    ext_group.add_argument("--extract-emails", action="store_true", help="Extract email addresses")
    ext_group.add_argument("--extract-phones", action="store_true", help="Extract phone numbers")

    # Output options
    out_group = parser.add_argument_group("Output Options")
    out_group.add_argument("-o", "--output-dir", type=str, default="./crawl_output", help="Output directory")
    out_group.add_argument("-f", "--format", type=str, default="json",
                          choices=["json", "csv", "markdown", "md"], help="Output format")
    out_group.add_argument("--filename", type=str, default=None, help="Output filename (without extension)")
    out_group.add_argument("--no-color", action="store_true", help="Disable colored output")
    out_group.add_argument("--theme", type=str, default="dark", choices=["dark", "light", "mono"],
                          help="Color theme")
    out_group.add_argument("--quiet", action="store_true", help="Suppress progress output")

    # Config options
    cfg_group = parser.add_argument_group("Configuration")
    cfg_group.add_argument("--config", type=str, default=None, help="Path to JSON config file")
    cfg_group.add_argument("--save-config", type=str, default=None, help="Save current config to file")
    cfg_group.add_argument("--checkpoint", action="store_true", default=True, help="Enable checkpoint/resume")
    cfg_group.add_argument("--resume", action="store_true", help="Resume from last checkpoint")
    cfg_group.add_argument("--log-level", type=str, default="INFO",
                           choices=["DEBUG", "INFO", "WARNING", "ERROR"], help="Log level")

    return parser


def main():
    """Main CLI entry point."""
    parser = create_parser()
    args = parser.parse_args()

    if not args.url:
        parser.print_help()
        sys.exit(0)

    # Disable color if requested
    if args.no_color:
        os.environ["NO_COLOR"] = "1"

    # Build config
    config_dict = {
        "max_urls": args.max_urls,
        "max_depth": args.max_depth,
        "same_domain": not args.cross_domain,
        "timeout": args.timeout,
        "max_retries": args.retries,
        "requests_per_second": args.rate_limit,
        "anti_detect": not args.no_anti_detect,
        "output_dir": args.output_dir,
        "output_format": "markdown" if args.format == "md" else args.format,
        "checkpoint": args.checkpoint,
        "theme": args.theme,
        "log_level": args.log_level,
        "proxy": args.proxy,
        "extract_emails": args.extract_emails,
        "extract_phones": args.extract_phones,
    }

    config = Config(config_dict=config_dict, config_file=args.config)

    # Save config if requested
    if args.save_config:
        config.save(args.save_config)
        print(f"Config saved to {args.save_config}")
        return

    # Initialize engine
    logger = Logger(level=args.log_level)
    engine = CrawlEngine(config=config, logger=logger, quiet=args.quiet)

    # Determine mode
    try:
        if args.crawl:
            result = engine.crawl(args.url)
        elif args.article:
            result = engine.extract_article(args.url)
        elif args.table:
            result = engine.extract_table(args.url, args.table_index)
        elif args.list:
            result = engine.extract_list(args.url)
        elif args.extract and args.selector:
            result = engine.extract_by_selector(args.url, args.selector)
        elif args.info:
            result = engine.get_page_info(args.url)
        else:
            # Default: single page extraction
            result = engine.extract(args.url)

        # Print result summary
        if result:
            output_files = result.get("output_files", [])
            if output_files:
                print(f"\n📁 Output files:")
                for f in output_files:
                    print(f"  → {f}")
            print(f"\n✅ Done!")

    except KeyboardInterrupt:
        print("\n\n⚠️  Crawl interrupted by user")
        engine.save_checkpoint()
        print("💾 Checkpoint saved. Use --resume to continue.")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Fatal error: {e}")
        if args.log_level == "DEBUG":
            import traceback
            traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
