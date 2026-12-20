# ChatGPT Shared Chat Exporter

Export a public ChatGPT shared conversation link to a clean Markdown file.

The exporter reads the structured data in a public share page. A personal share is a snapshot and can contain just one assistant response. Later messages appear only if the owner updates the share. See [OpenAI’s sharing guide](https://help.openai.com/en/articles/7925741-chatgpt-shared-links-faq) for access and visibility rules.

The CLI works without an account or browser cookies. Private `/c/...` URLs, workspace-only pages and scheduled tasks are outside its scope. The export includes the source URL, so treat it as sensitive when sharing files.

## Features

- exports public `https://chatgpt.com/share/...` links
- preserves Markdown-formatted message content, including headings, lists, code blocks, and tables
- records the title, source URL and message count, plus timestamps, model and message IDs when available
- labels a public share identifier as `share_id` in YAML when no conversation ID is supplied
- keeps Markdown links and available attachment metadata without downloading linked images or files
- converts Markdown exports to clean PDF files
- supports RTL PDF layout for Persian/Arabic chats
- supports custom PDF font family, font file, font size, page size, and margins
- can include additional branches and hidden nodes if the page provides them

## Requirements

- Python 3.9 or newer
- network access to `chatgpt.com` for live exports

## Quick Start

Run directly from the repository:

```bash
python3 main.py "https://chatgpt.com/share/YOUR_SHARE_ID"
```

By default, exports are written to `exports/`, which is ignored by Git so private chat content is not committed accidentally.

## Install Locally

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e .
chatgpt-share-exporter "https://chatgpt.com/share/YOUR_SHARE_ID"
```

This installs the PDF dependencies too. In a new shell, run `source .venv/bin/activate` from the repository before using the installed commands.

If the live request encounters a browser challenge, save the public page source as UTF-8 HTML and use the same share URL for attribution.

```bash
chatgpt-share-exporter "https://chatgpt.com/share/YOUR_SHARE_ID" --html-file share.html
```

The saved HTML must contain the conversation data. A saved challenge or sign-in page will fail.

## Options

```bash
chatgpt-share-exporter URL --timezone UTC
chatgpt-share-exporter URL --include-hidden
chatgpt-share-exporter URL --all-nodes
chatgpt-share-exporter URL --stdout
chatgpt-share-exporter URL -o my_exports --overwrite
```

- `--timezone`: format message times in `local`, `UTC`, or an IANA timezone like `Asia/Tehran`
- `--include-hidden`: include filtered messages present in the page. This cannot recover undisclosed content
- `--all-nodes`: include alternate branches when present. Visibility filters still apply. Without this option, ambiguous branches cause an error
- `--stdout`: print Markdown instead of writing a file
- `--overwrite`: replace the default output file instead of creating a numbered copy
- `--html-file`: parse an already downloaded share page instead of fetching the URL
- `--timeout`: set the download timeout in seconds

## Convert Exports To PDF

Convert every Markdown export in `exports/`:

```bash
chatgpt-share-exporter pdf exports
```

or use the dedicated command:

```bash
chatgpt-export-to-pdf exports
```

Generate an RTL PDF:

```bash
chatgpt-share-exporter pdf exports --rtl
```

Use a custom font and size:

```bash
chatgpt-share-exporter pdf exports \
  --font-family Vazirmatn \
  --font-path ./fonts/Vazirmatn-Regular.ttf \
  --font-size 14
```

PDF options:

- `--direction auto|ltr|rtl`: choose PDF text direction. Default: `auto`
- `--rtl`: shortcut for `--direction rtl`
- `--ltr`: shortcut for `--direction ltr`
- `--font-family`: preferred body font family. Default: `Vazirmatn`
- `--font-path`: explicit `.ttf` or `.otf` font file path
- `--font-size`: base font size in points. Default: `14`
- `--page-size A4|Letter`: PDF page size. Default: `A4`
- `--margin-mm`: page margin in millimeters. Default: `16`
- `--recursive`: convert Markdown files in nested export directories
- `--overwrite`: replace existing PDF files

Generated PDFs are written to `pdf_exports/`, which is ignored by Git.

For best Persian output, install Vazirmatn locally or pass its font file with `--font-path`. If Vazirmatn is not installed, the converter searches for common system fallbacks such as Arial Unicode, Tahoma, DejaVu Sans, and Noto Arabic fonts.

## Development

From a virtual environment in the repository root, install the development tools and run the checks used by CI.

```bash
python -m pip install -e ".[dev]"
ruff check .
ruff format --check .
python -m unittest discover -s tests -v
python -m build
```

The build produces a source archive and wheel in `dist/`. See [CONTRIBUTING.md](CONTRIBUTING.md) for testing and privacy guidelines.

## Notes

- The parser supports `__WEB_MOBILE_DATA__` pages with shared messages, React Router streams and legacy `__NEXT_DATA__` pages. These are internal page formats and may change.
- PDFs render a subset of Markdown. Interactive widgets, images and math may appear as text or links.
- Tests use synthetic data and run offline.
- This project is not affiliated with OpenAI.
