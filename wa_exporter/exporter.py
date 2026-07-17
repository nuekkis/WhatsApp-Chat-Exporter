"""Top-level convenience API: parse once, render everywhere."""

from __future__ import annotations

from pathlib import Path
from typing import Iterable, Optional, Union

from .parser import ChatMessage, parse_chat
from .renderer import render_html, render_json, render_pdf


def export(
    input_path: Union[str, Path],
    output_dir: Union[str, Path],
    *,
    chat_name: Optional[str] = None,
    owner_name: str = "",
    fmt: Iterable[str] = ("html", "json"),
    quiet: bool = False,
) -> dict[str, Path]:
    """Parse a WhatsApp export file and render it in the requested formats.

    Args:
        input_path: Path to the WhatsApp `.txt` export.
        output_dir: Directory where the rendered files are written.
        chat_name: Title used in the HTML header. Defaults to the file stem.
        owner_name: Sender name treated as "you". Auto-detected when empty.
        fmt: Iterable of formats to produce: "html", "json", "pdf".
        quiet: Suppress stdout messages.

    Returns:
        Mapping of fmt -> written file path. Skipped formats (e.g. PDF
        when weasyprint is missing) are not present in the map.
    """
    input_path = Path(input_path)
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    if not input_path.exists():
        raise FileNotFoundError(f"WhatsApp export not found: {input_path}")

    chat_name = chat_name or input_path.stem
    fmt = list(fmt)

    messages = parse_chat(input_path)
    if not quiet:
        print(f"[wa-exporter] Parsed {len(messages)} messages from {input_path.name}")

    written: dict[str, Path] = {}
    slug = _slug(chat_name)

    if "html" in fmt:
        path = output_dir / f"{slug}.html"
        path.write_text(
            render_html(messages, chat_name=chat_name, owner_name=owner_name),
            encoding="utf-8",
        )
        written["html"] = path
        if not quiet:
            print(f"[wa-exporter] Wrote {path}")

    if "json" in fmt:
        path = output_dir / f"{slug}.json"
        path.write_text(render_json(messages), encoding="utf-8")
        written["json"] = path
        if not quiet:
            print(f"[wa-exporter] Wrote {path}")

    if "pdf" in fmt:
        path = output_dir / f"{slug}.pdf"
        result = render_pdf(
            messages, path, chat_name=chat_name, owner_name=owner_name
        )
        if result is not None:
            written["pdf"] = result
            if not quiet:
                print(f"[wa-exporter] Wrote {path}")
        elif not quiet:
            print("[wa-exporter] PDF skipped — weasyprint is not installed")

    return written


def _slug(name: str) -> str:
    keep = "-_"
    out = "".join(c if (c.isalnum() or c in keep) else "-" for c in name)
    while "--" in out:
        out = out.replace("--", "-")
    return out.strip("-").lower() or "chat"
