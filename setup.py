#!/usr/bin/env python3
"""Setup script for CrawlPilot-CLI."""

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as f:
    long_description = f.read()

setup(
    name="crawlpilot-cli",
    version="1.0.0",
    description="Lightweight Terminal Adaptive Intelligent Web Crawling Engine",
    long_description=long_description,
    long_description_content_type="text/markdown",
    author="LobsterDev",
    license="MIT",
    python_requires=">=3.9",
    packages=find_packages(),
    package_dir={"": "."},
    entry_points={
        "console_scripts": [
            "crawlpilot=crawlpilot.cli:main",
        ],
    },
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Internet :: WWW/HTTP",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "Environment :: Console",
        "Operating System :: OS Independent",
    ],
    keywords=["crawler", "scraper", "web-crawling", "cli", "html-parser", "data-extraction"],
)
