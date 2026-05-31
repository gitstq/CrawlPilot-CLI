<div align="center">

# 🚀 CrawlPilot-CLI

**Lightweight Terminal Adaptive Intelligent Web Crawling Engine**
**轻量级终端自适应智能网页爬虫引擎**

[![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Zero Dependencies](https://img.shields.io/badge/Dependencies-Zero_Core-success.svg)]()
[![Tests](https://img.shields.io/badge/Tests-42%20Passed-brightgreen.svg)]()
[![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20macOS%20%7C%20Linux-lightgrey.svg)]()

[English](#english) · [简体中文](#简体中文) · [繁體中文](#繁體中文)

</div>

---

## 简体中文

### 🎉 项目介绍

CrawlPilot-CLI 是一款**零外部依赖**的轻量级终端智能网页爬虫引擎，专为开发者日常数据采集需求设计。它集成了智能HTML解析、自适应元素定位、反反爬策略、结构化数据提取、多格式导出和实时TUI仪表盘等核心能力，开箱即用，无需安装任何第三方库。

**灵感来源：** 在日常开发中，数据采集是最常见的需求之一，但现有工具要么过于笨重（Scrapy），要么依赖过多（BeautifulSoup + Requests + lxml），要么配置复杂。CrawlPilot-CLI 旨在提供一个**零依赖、单命令、智能化**的轻量替代方案。

**差异化亮点：**
- 🧠 **智能元素定位** — 自动生成CSS选择器，支持模糊文本匹配和结构相似度搜索
- 🛡️ **内置反反爬** — UA轮换、随机延迟、Referer伪装、自适应限速，零配置即可绕过基础检测
- 📊 **结构化数据提取** — 自动识别并提取表格、文章、列表、链接、图片等结构化内容
- 📦 **多格式导出** — 一键导出为JSON、CSV、Markdown格式
- 🎨 **TUI仪表盘** — 实时彩色进度条、状态监控、统计面板
- 💾 **断点续爬** — 自动保存检查点，支持中断后恢复
- 🚫 **零外部依赖** — 核心功能完全基于Python标准库，无需pip install

### ✨ 核心特性

| 特性 | 描述 |
|------|------|
| 🔍 **智能HTML解析** | 基于标准库的轻量DOM解析器，支持CSS选择器、属性查找、文本搜索 |
| 🎯 **自适应元素定位** | 自动检测列表容器、文章正文、数据表格，无需手动指定选择器 |
| 🔄 **UA自动轮换** | 内置11+主流浏览器UA，每次请求自动切换 |
| ⏱️ **智能请求延迟** | 随机延迟 + 自适应限速，遇到429/403自动退避 |
| 📋 **表格提取** | 自动提取页面所有表格，支持转为字典列表 |
| 📝 **文章提取** | 智能识别文章正文，提取标题、作者、日期、摘要 |
| 📊 **列表提取** | 自动检测并提取重复结构列表（商品列表、搜索结果等） |
| 📤 **多格式导出** | JSON / CSV / Markdown 一键导出 |
| 🎨 **彩色TUI** | 暗色/亮色/单色三种主题，进度条+实时统计 |
| 💾 **断点续爬** | 自动保存爬取状态，支持 `--resume` 恢复 |
| 🌐 **多页爬取** | 支持同域/跨域链接跟踪，深度可控 |
| 📧 **联系信息提取** | 可选提取邮箱、电话号码 |

### 🚀 快速开始

#### 环境要求

- Python 3.9 或更高版本
- 无需任何第三方依赖（核心功能）

#### 安装

```bash
# 克隆仓库
git clone https://github.com/gitstq/CrawlPilot-CLI.git
cd CrawlPilot-CLI

# 直接使用（无需安装）
python -m crawlpilot.cli --help

# 或安装为命令行工具
pip install .
crawlpilot --help
```

#### 基本用法

```bash
# 提取单个页面的所有内容
crawlpilot https://example.com

# 提取文章内容
crawlpilot https://example.com/article --article --format markdown

# 提取表格数据
crawlpilot https://example.com/data --table --format csv

# 提取列表项
crawlpilot https://example.com/products --list

# 使用CSS选择器提取
crawlpilot https://example.com --extract --selector ".content"

# 多页爬取模式
crawlpilot https://example.com --crawl --max-urls 50 --max-depth 2

# 获取页面基本信息
crawlpilot https://example.com --info
```

### 📖 详细使用指南

#### 爬取模式

```bash
# 全站爬取（跟踪链接）
crawlpilot https://example.com --crawl \
  --max-urls 100 \
  --max-depth 3 \
  --same-domain \
  --rate-limit 2.0 \
  --output-dir ./results \
  --format json

# 跨域爬取
crawlpilot https://example.com --crawl --cross-domain --max-urls 200

# 使用代理
crawlpilot https://example.com --crawl --proxy http://127.0.0.1:7890
```

#### 数据提取

```bash
# 提取文章（自动识别正文）
crawlpilot https://blog.example.com/post --article -f markdown

# 提取所有表格
crawlpilot https://example.com/data --table --table-index -1

# 提取指定表格
crawlpilot https://example.com/data --table --table-index 0

# 提取列表（自动检测或指定选择器）
crawlpilot https://example.com/products --list
crawlpilot https://example.com/products --list --selector ".product-list"

# 提取邮箱和电话
crawlpilot https://example.com/contact --extract-emails --extract-phones
```

#### 输出控制

```bash
# JSON格式（默认）
crawlpilot https://example.com -f json -o ./output

# CSV格式
crawlpilot https://example.com -f csv -o ./output

# Markdown格式
crawlpilot https://example.com -f markdown -o ./output

# 自定义文件名
crawlpilot https://example.com --filename my_data

# 禁用彩色输出
crawlpilot https://example.com --no-color

# 切换主题
crawlpilot https://example.com --theme light
```

#### 配置文件

```bash
# 使用配置文件
crawlpilot https://example.com --config config.json

# 保存当前配置
crawlpilot https://example.com --save-config my_config.json

# 从检查点恢复
crawlpilot https://example.com --crawl --resume
```

### 💡 设计思路与迭代规划

#### 设计理念

CrawlPilot-CLI 遵循以下核心设计原则：

1. **零依赖哲学** — 核心功能完全基于Python标准库（`urllib`, `html.parser`, `re`, `json`），确保在任何Python环境下都能直接运行
2. **渐进增强** — 基础功能零依赖，高级功能（如浏览器自动化）可通过可选依赖扩展
3. **智能优先** — 自动检测页面结构，减少手动配置，让用户用最少的参数获取最多的数据
4. **开发者友好** — 清晰的CLI输出、彩色TUI、详细的日志，让调试和监控变得简单

#### 技术选型

| 组件 | 选型 | 原因 |
|------|------|------|
| HTTP客户端 | `urllib` (stdlib) | 零依赖，满足基础HTTP需求 |
| HTML解析 | 自研DOM解析器 | 比html.parser更强大的DOM树操作 |
| CSS选择器 | 自研选择器引擎 | 支持常见选择器语法 |
| 反反爬 | 自研策略引擎 | UA轮换+延迟+Referer伪装 |
| 数据导出 | `json`/`csv` (stdlib) | 零依赖，格式覆盖广 |

#### 后续迭代计划

- [ ] 🔄 **可选依赖增强** — 支持 `requests`/`httpx` 作为可选后端
- [ ] 🌐 **浏览器模式** — 集成 Playwright/Selenium 作为可选DynamicFetcher
- [ ] 🧠 **LLM智能解析** — 集成LLM自动理解页面结构并提取数据
- [ ] 📊 **可视化面板** — Web UI实时监控爬取进度
- [ ] 🔌 **插件系统** — 支持自定义提取器和导出器
- [ ] 🗄️ **存储后端** — 支持SQLite/Redis结果存储

### 📦 打包与部署

#### 作为CLI工具使用

```bash
# 无需安装，直接运行
python -m crawlpilot.cli <url> [options]
```

#### 安装为系统命令

```bash
pip install .
crawlpilot <url> [options]
```

#### 作为Python库使用

```python
from crawlpilot.engine import CrawlEngine
from crawlpilot.utils.config import Config

# 创建配置
config = Config(config_dict={
    "max_urls": 50,
    "output_dir": "./results",
    "output_format": "json",
})

# 创建引擎
engine = CrawlEngine(config=config)

# 提取文章
article = engine.extract_article("https://example.com/article")

# 提取表格
table = engine.extract_table("https://example.com/data")

# 多页爬取
results = engine.crawl("https://example.com")
```

#### 兼容环境

| 环境 | 支持情况 |
|------|---------|
| Python 3.9 | ✅ |
| Python 3.10 | ✅ |
| Python 3.11 | ✅ |
| Python 3.12 | ✅ |
| Windows | ✅ |
| macOS | ✅ |
| Linux | ✅ |

### 🤝 贡献指南

欢迎贡献代码！请阅读 [CONTRIBUTING.md](CONTRIBUTING.md) 了解详情。

**快速步骤：**
1. Fork 本仓库
2. 创建特性分支：`git checkout -b feature/your-feature`
3. 提交更改：`git commit -m 'feat: add your feature'`
4. 推送分支：`git push origin feature/your-feature`
5. 创建 Pull Request

### 📄 开源协议

本项目基于 [MIT License](LICENSE) 开源。

---

## English

### 🎉 Introduction

CrawlPilot-CLI is a **zero-dependency** lightweight terminal intelligent web crawling engine designed for developers' daily data collection needs. It integrates smart HTML parsing, adaptive element locating, anti-detection strategies, structured data extraction, multi-format export, and a real-time TUI dashboard — ready to use out of the box without installing any third-party libraries.

**Inspiration:** Data collection is one of the most common needs in development, but existing tools are either too heavy (Scrapy), have too many dependencies (BeautifulSoup + Requests + lxml), or require complex configuration. CrawlPilot-CLI aims to provide a **zero-dependency, single-command, intelligent** lightweight alternative.

**Differentiation Highlights:**
- 🧠 **Smart Element Locating** — Auto-generates CSS selectors, supports fuzzy text matching and structural similarity search
- 🛡️ **Built-in Anti-Detection** — UA rotation, random delays, referer spoofing, adaptive rate limiting — bypass basic detection with zero config
- 📊 **Structured Data Extraction** — Auto-detects and extracts tables, articles, lists, links, images and more
- 📦 **Multi-Format Export** — One-click export to JSON, CSV, Markdown
- 🎨 **TUI Dashboard** — Real-time colored progress bar, status monitoring, statistics panel
- 💾 **Checkpoint & Resume** — Auto-saves crawl state, supports resume after interruption
- 🚫 **Zero External Dependencies** — Core functionality built entirely on Python stdlib

### ✨ Core Features

| Feature | Description |
|---------|-------------|
| 🔍 **Smart HTML Parsing** | Lightweight DOM parser based on stdlib with CSS selector, attribute search, text search |
| 🎯 **Adaptive Element Locating** | Auto-detects list containers, article body, data tables — no manual selectors needed |
| 🔄 **UA Auto-Rotation** | 11+ mainstream browser UAs built-in, auto-switched per request |
| ⏱️ **Smart Request Delay** | Random delay + adaptive rate limiting, auto-backoff on 429/403 |
| 📋 **Table Extraction** | Auto-extracts all page tables, converts to list of dicts |
| 📝 **Article Extraction** | Smart article body detection with title, author, date, summary |
| 📊 **List Extraction** | Auto-detects repeated-structure lists (products, search results, etc.) |
| 📤 **Multi-Format Export** | JSON / CSV / Markdown one-click export |
| 🎨 **Colored TUI** | Dark/Light/Mono themes, progress bar + real-time stats |
| 💾 **Checkpoint & Resume** | Auto-saves crawl state, supports `--resume` |
| 🌐 **Multi-Page Crawling** | Same-domain/cross-domain link following, depth control |
| 📧 **Contact Info Extraction** | Optional email and phone number extraction |

### 🚀 Quick Start

#### Requirements

- Python 3.9+
- No third-party dependencies required (core features)

#### Installation

```bash
# Clone the repository
git clone https://github.com/gitstq/CrawlPilot-CLI.git
cd CrawlPilot-CLI

# Use directly (no installation needed)
python -m crawlpilot.cli --help

# Or install as CLI tool
pip install .
crawlpilot --help
```

#### Basic Usage

```bash
# Extract all content from a single page
crawlpilot https://example.com

# Extract article content
crawlpilot https://example.com/article --article --format markdown

# Extract table data
crawlpilot https://example.com/data --table --format csv

# Extract list items
crawlpilot https://example.com/products --list

# Extract by CSS selector
crawlpilot https://example.com --extract --selector ".content"

# Multi-page crawl mode
crawlpilot https://example.com --crawl --max-urls 50 --max-depth 2

# Get page info only
crawlpilot https://example.com --info
```

### 📖 Detailed Usage Guide

#### Crawl Mode

```bash
# Full site crawl (follow links)
crawlpilot https://example.com --crawl \
  --max-urls 100 \
  --max-depth 3 \
  --same-domain \
  --rate-limit 2.0 \
  --output-dir ./results \
  --format json

# Cross-domain crawl
crawlpilot https://example.com --crawl --cross-domain --max-urls 200

# Use proxy
crawlpilot https://example.com --crawl --proxy http://127.0.0.1:7890
```

#### Data Extraction

```bash
# Extract article (auto-detect body)
crawlpilot https://blog.example.com/post --article -f markdown

# Extract all tables
crawlpilot https://example.com/data --table --table-index -1

# Extract specific table
crawlpilot https://example.com/data --table --table-index 0

# Extract lists (auto-detect or specify selector)
crawlpilot https://example.com/products --list
crawlpilot https://example.com/products --list --selector ".product-list"

# Extract emails and phones
crawlpilot https://example.com/contact --extract-emails --extract-phones
```

#### Use as Python Library

```python
from crawlpilot.engine import CrawlEngine
from crawlpilot.utils.config import Config

config = Config(config_dict={
    "max_urls": 50,
    "output_dir": "./results",
    "output_format": "json",
})

engine = CrawlEngine(config=config)

# Extract article
article = engine.extract_article("https://example.com/article")

# Extract table
table = engine.extract_table("https://example.com/data")

# Multi-page crawl
results = engine.crawl("https://example.com")
```

### 💡 Design Philosophy & Roadmap

#### Design Principles

1. **Zero-Dependency Philosophy** — Core built entirely on Python stdlib
2. **Progressive Enhancement** — Basic features zero-dep, advanced via optional deps
3. **Smart First** — Auto-detect page structure, minimize manual config
4. **Developer-Friendly** — Clear CLI output, colored TUI, detailed logging

#### Roadmap

- [ ] 🔄 **Optional Dependency Enhancement** — `requests`/`httpx` as optional backends
- [ ] 🌐 **Browser Mode** — Playwright/Selenium as optional DynamicFetcher
- [ ] 🧠 **LLM Smart Parsing** — LLM-powered page structure understanding
- [ ] 📊 **Visual Dashboard** — Web UI for real-time monitoring
- [ ] 🔌 **Plugin System** — Custom extractors and exporters
- [ ] 🗄️ **Storage Backends** — SQLite/Redis result storage

### 🤝 Contributing

Contributions are welcome! Please read [CONTRIBUTING.md](CONTRIBUTING.md) for details.

### 📄 License

This project is licensed under the [MIT License](LICENSE).

---

## 繁體中文

### 🎉 專案介紹

CrawlPilot-CLI 是一款**零外部依賴**的輕量級終端智慧網頁爬蟲引擎，專為開發者日常資料採集需求設計。它整合了智慧HTML解析、自適應元素定位、反反爬策略、結構化資料提取、多格式匯出和即時TUI儀表板等核心能力，開箱即用，無需安裝任何第三方函式庫。

**靈感來源：** 在日常開發中，資料採集是最常見的需求之一，但現有工具要麼過於笨重（Scrapy），要麼依賴過多（BeautifulSoup + Requests + lxml），要麼配置複雜。CrawlPilot-CLI 旨在提供一個**零依賴、單命令、智慧化**的輕量替代方案。

**差異化亮點：**
- 🧠 **智慧元素定位** — 自動生成CSS選擇器，支援模糊文字比對和結構相似度搜尋
- 🛡️ **內建反反爬** — UA輪換、隨機延遲、Referer偽裝、自適應限速，零配置即可繞過基礎檢測
- 📊 **結構化資料提取** — 自動識別並提取表格、文章、列表、連結、圖片等結構化內容
- 📦 **多格式匯出** — 一鍵匯出為JSON、CSV、Markdown格式
- 🎨 **TUI儀表板** — 即時彩色進度條、狀態監控、統計面板
- 💾 **斷點續爬** — 自動儲存檢查點，支援中斷後恢復
- 🚫 **零外部依賴** — 核心功能完全基於Python標準函式庫，無需pip install

### ✨ 核心特性

| 特性 | 描述 |
|------|------|
| 🔍 **智慧HTML解析** | 基於標準函式庫的輕量DOM解析器，支援CSS選擇器、屬性查找、文字搜尋 |
| 🎯 **自適應元素定位** | 自動檢測列表容器、文章正文、資料表格，無需手動指定選擇器 |
| 🔄 **UA自動輪換** | 內建11+主流瀏覽器UA，每次請求自動切換 |
| ⏱️ **智慧請求延遲** | 隨機延遲 + 自適應限速，遇到429/403自動退避 |
| 📋 **表格提取** | 自動提取頁面所有表格，支援轉為字典列表 |
| 📝 **文章提取** | 智慧識別文章正文，提取標題、作者、日期、摘要 |
| 📊 **列表提取** | 自動檢測並提取重複結構列表（商品列表、搜尋結果等） |
| 📤 **多格式匯出** | JSON / CSV / Markdown 一鍵匯出 |
| 🎨 **彩色TUI** | 暗色/亮色/單色三種主題，進度條+即時統計 |
| 💾 **斷點續爬** | 自動儲存爬取狀態，支援 `--resume` 恢復 |
| 🌐 **多頁爬取** | 支援同域/跨域連結跟蹤，深度可控 |
| 📧 **聯絡資訊提取** | 可選提取郵箱、電話號碼 |

### 🚀 快速開始

#### 環境要求

- Python 3.9 或更高版本
- 無需任何第三方依賴（核心功能）

#### 安裝

```bash
# 克隆倉庫
git clone https://github.com/gitstq/CrawlPilot-CLI.git
cd CrawlPilot-CLI

# 直接使用（無需安裝）
python -m crawlpilot.cli --help

# 或安裝為命令列工具
pip install .
crawlpilot --help
```

#### 基本用法

```bash
# 提取單個頁面的所有內容
crawlpilot https://example.com

# 提取文章內容
crawlpilot https://example.com/article --article --format markdown

# 提取表格資料
crawlpilot https://example.com/data --table --format csv

# 提取列表項
crawlpilot https://example.com/products --list

# 使用CSS選擇器提取
crawlpilot https://example.com --extract --selector ".content"

# 多頁爬取模式
crawlpilot https://example.com --crawl --max-urls 50 --max-depth 2
```

### 📖 詳細使用指南

#### 作為Python庫使用

```python
from crawlpilot.engine import CrawlEngine
from crawlpilot.utils.config import Config

config = Config(config_dict={
    "max_urls": 50,
    "output_dir": "./results",
    "output_format": "json",
})

engine = CrawlEngine(config=config)

# 提取文章
article = engine.extract_article("https://example.com/article")

# 提取表格
table = engine.extract_table("https://example.com/data")

# 多頁爬取
results = engine.crawl("https://example.com")
```

### 💡 設計思路與迭代規劃

#### 設計理念

1. **零依賴哲學** — 核心功能完全基於Python標準函式庫
2. **漸進增強** — 基礎功能零依賴，高級功能可通過可選依賴擴展
3. **智慧優先** — 自動檢測頁面結構，減少手動配置
4. **開發者友好** — 清晰的CLI輸出、彩色TUI、詳細的日誌

#### 後續迭代計劃

- [ ] 🔄 **可選依賴增強** — 支援 `requests`/`httpx` 作為可選後端
- [ ] 🌐 **瀏覽器模式** — 整合 Playwright/Selenium 作為可選DynamicFetcher
- [ ] 🧠 **LLM智慧解析** — 整合LLM自動理解頁面結構並提取資料
- [ ] 📊 **可視化面板** — Web UI即時監控爬取進度
- [ ] 🔌 **插件系統** — 支援自定義提取器和匯出器
- [ ] 🗄️ **儲存後端** — 支援SQLite/Redis結果儲存

### 📦 打包與部署

#### 相容環境

| 環境 | 支援情況 |
|------|---------|
| Python 3.9 | ✅ |
| Python 3.10 | ✅ |
| Python 3.11 | ✅ |
| Python 3.12 | ✅ |
| Windows | ✅ |
| macOS | ✅ |
| Linux | ✅ |

### 🤝 貢獻指南

歡迎貢獻程式碼！請閱讀 [CONTRIBUTING.md](CONTRIBUTING.md) 了解詳情。

### 📄 開源協議

本專案基於 [MIT License](LICENSE) 開源。

---

<div align="center">

**Made with ❤️ by [LobsterDev](https://github.com/gitstq)**

**Powered by GLM-5.1**

</div>
