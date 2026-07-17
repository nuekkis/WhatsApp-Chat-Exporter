<div align="center">

# 💬 WhatsApp-Chat-Exporter

**Turn a WhatsApp "Export chat" `.txt` into a beautiful, offline, privacy-first HTML / JSON / PDF archive.**

<br>

[![Stars](https://img.shields.io/github/stars/nuekkis/WhatsApp-Chat-Exporter?style=for-the-badge&logo=github&logoColor=white&color=ffcc00)](https://github.com/nuekkis/WhatsApp-Chat-Exporter/stargazers)
[![Forks](https://img.shields.io/github/forks/nuekkis/WhatsApp-Chat-Exporter?style=for-the-badge&logo=github&logoColor=white&color=blue)](https://github.com/nuekkis/WhatsApp-Chat-Exporter/network/members)
[![Issues](https://img.shields.io/github/issues/nuekkis/WhatsApp-Chat-Exporter?style=for-the-badge&logo=github&logoColor=white&color=orange)](https://github.com/nuekkis/WhatsApp-Chat-Exporter/issues)
[![License: MIT](https://img.shields.io/github/license/nuekkis/WhatsApp-Chat-Exporter?style=for-the-badge&logo=opensourceinitiative&logoColor=white&color=green)](LICENSE)

<br>

[![Python](https://img.shields.io/badge/Python-3.8+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg?style=for-the-badge)](https://github.com/psf/black)
[![Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)

<br>

[![Tests](https://github.com/nuekkis/WhatsApp-Chat-Exporter/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/nuekkis/WhatsApp-Chat-Exporter/actions/workflows/tests.yml)
[![codecov](https://img.shields.io/codecov/c/github/nuekkis/WhatsApp-Chat-Exporter?logo=codecov&logoColor=white)](https://codecov.io/gh/nuekkis/WhatsApp-Chat-Exporter)
[![CodeFactor](https://www.codefactor.io/repository/github/nuekkis/WhatsApp-Chat-Exporter/badge)](https://www.codefactor.io/repository/github/nuekkis/WhatsApp-Chat-Exporter)

<br>

[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg?style=for-the-badge&logo=github)](CONTRIBUTING.md)
[![Contributors](https://img.shields.io/github/contributors/nuekkis/WhatsApp-Chat-Exporter?style=for-the-badge&logo=github&color=purple)](https://github.com/nuekkis/WhatsApp-Chat-Exporter/graphs/contributors)
[![Last Commit](https://img.shields.io/github/last-commit/nuekkis/WhatsApp-Chat-Exporter?style=for-the-badge&logo=git&logoColor=white)](https://github.com/nuekkis/WhatsApp-Chat-Exporter/commits/main)

<br>

<p align="center">
  <b>⭐ If this saved your chat history from being lost, give it a star — it really helps!</b>
</p>

</div>

---

## 💡 Why

WhatsApp doesn't let you download your chat history as a real archive — all you get from "Export chat" is a `.txt` file full of timestamps, dashes and raw text. If you want to **keep a memory**, print a conversation, give it as a gift, or back up years of messages in a way a human can actually read, you're stuck.

This tool turns that flat `.txt` into a styled, self-contained **HTML page** that looks like WhatsApp Web, plus a clean **JSON** export for programmatic use and (optionally) a **PDF** for email / printing.

Everything runs **locally** — nothing is uploaded, no server involved.

## ✨ Features

- 📄 Parse WhatsApp exports for **Android** (`21/12/2023, 14:30 - Alice: Hi`) and **iOS** (`[21/12/2023, 14:30] Alice: Hi`)
- 🌍 Handles **multi-locale** date layouts (DD/MM/YYYY and MM/DD/YYYY), 12h and 24h time
- 🧠 Detects **system / status messages** ("security code changed", calls, group changes, …) and renders them differently
- 🎨 Renders a **self-contained HTML** with the WhatsApp Web bubble look — no external CSS, fonts, or scripts
- 🔁 Auto-detects who "you" are (most frequent sender) and aligns your messages right with green bubbles
- 📜 Produces **JSON** export for programmatic use or importing elsewhere
- 📑 Optional **PDF** export via `weasyprint` (install only if you need it)
- 🔒 **100% offline** — no telemetry, no analytics, no network calls
- ✍️ Handles **multi-line messages** (line breaks inside a single message stay intact)

## 🚀 Installation

```bash
git clone https://github.com/nuekkis/WhatsApp-Chat-Exporter.git
cd WhatsApp-Chat-Exporter
pip install .
```

You now have a `wa-exporter` command.

### Optional: PDF output

PDF export needs `weasyprint`:

```bash
pip install wa-exporter[pdf]
```

If you don't have it, the CLI just skips PDF silently and produces HTML/JSON.

## 📲 Getting your chat file from WhatsApp

1. Open the chat in WhatsApp.
2. Tap the **three dots** (Android) or contact name (iOS) → **More** → **Export chat**.
3. Choose **Without Media** (this tool only processes the chat text).
4. Send the resulting `.txt` file to yourself (email, save to disk, …).
5. Feed it to `wa-exporter`.

## ⚡ Quick Start

```bash
wa-exporter chat.txt -o output/
```

This produces `output/chat.html` and `output/chat.json`. Open the HTML in any browser — done.

### Produce a PDF too

```bash
wa-exporter chat.txt -o output/ -f html json pdf --name "Best Friends"
```

## 📚 Usage

```
wa-exporter <input.txt> -o <output_dir> [-f html json pdf] [--name "Chat Title"] [--owner "You"]
```

| Option          | Description                                        |
| --------------- | -------------------------------------------------- |
| `input`         | WhatsApp export `.txt` file                         |
| `-o, --output-dir` | Directory to write the rendered file(s)         |
| `-f, --format`  | One or more of `html`, `json`, `pdf` (default: `html json`) |
| `--name`        | Title shown in the HTML header (default: file name) |
| `--owner`       | Sender name treated as "you" (auto-detected if empty) |
| `--quiet`       | Suppress progress messages                          |

## 🔒 Privacy First

| Question                                | Answer                                                  |
| --------------------------------------- | ------------------------------------------------------- |
| Does it upload my chats?                | **No.** Everything runs locally on your computer.       |
| Does it send analytics or telemetry?    | **No.** Zero network calls are made by the tool.        |
| Are my files stored somewhere?          | There's nothing to store — they never left your disk.   |
| Can I use it on private conversations?  | Yes — read the source, it's ~300 lines of Python.       |

The HTML output is **fully self-contained**: no external CSS, no fonts, no CDN, no analytics. You can open it on an airplane.

## 🐍 Use as a Library

```python
from wa_exporter import parse_chat, render_html, render_json, export

# Parse messages directly
messages = parse_chat("chat.txt")
for m in messages:
    print(m.timestamp, m.sender, "->", m.body[:40])

# Render HTML
html = render_html(messages, chat_name="My Best Friend")

# One-shot all-in-one export
written = export("chat.txt", "output", fmt=["html", "json"])
print(written)  # {'html': Path(...), 'json': Path(...)}
```

See [`examples/`](examples/) for more runnable snippets.

## ❓ FAQ

**Does it export media (photos, videos, voice messages)?**
No. WhatsApp's "Export chat" writes text only — media references appear as `<attached>` placeholders in the `.txt`. This tool renders those as text. (Media extraction from a backup database is on the roadmap.)

**Does it support group chats?**
Yes — each sender is shown with their own bubble color/initials.

**Does it work offline?**
Completely. Once installed, zero network calls.

**Is there a GUI?**
Not yet. The CLI is intentionally lightweight.

## 🤝 Contributing

Contributions are welcome, and star the repo first ❤️

```bash
git clone https://github.com/nuekkis/WhatsApp-Chat-Exporter.git
cd WhatsApp-Chat-Exporter
pip install -e ".[test,pdf]"
pytest
```

See [CONTRIBUTING.md](CONTRIBUTING.md). If you have a chat in a locale/format not covered, dump the offending line into an issue (redact names) — locale coverage is the easiest way to help.

## 📄 License

[MIT License](LICENSE) © nuekkis — free for personal and commercial use.

---

<br>

<div align="center">

**Made with ☕ and the firm belief that your memories belong on your computer.**

[Report a bug](https://github.com/nuekkis/WhatsApp-Chat-Exporter/issues) ·
[Request a feature](https://github.com/nuekkis/WhatsApp-Chat-Exporter/issues/new?labels=enhancement)

</div>
