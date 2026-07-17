"""Renderers for parsed WhatsApp chats.

Three formats are supported out of the box:

  * HTML  — a single self-contained .html file styled to look like the
            WhatsApp Web UI. No external resources, fully offline.
  * JSON  — minimal structured export for programmatic use.
  * PDF   — produced from the same HTML through `weasyprint` if it is
            installed. Disabled gracefully otherwise (returns None).

All renderers consume the ChatMessage list produced by `parser.parse_chat`.
"""

from __future__ import annotations

import html
import json
from datetime import datetime
from pathlib import Path
from typing import Iterable, Optional, Union

from .parser import ChatMessage


_TS_FORMAT = "%d/%m/%Y %H:%M"


def _slug(name: str) -> str:
    keep = "-_"
    out = "".join(c if (c.isalnum() or c in keep) else "-" for c in name)
    while "--" in out:
        out = out.replace("--", "-")
    return out.strip("-").lower() or "anon"


def _initials(name: str) -> str:
    parts = [p for p in name.replace("+", " ").split() if p]
    if not parts:
        return "?"
    if len(parts) == 1:
        return parts[0][0].upper()
    return (parts[0][0] + parts[-1][0]).upper()


def _avatar_color(name: str) -> str:
    palette = [
        "#E07C7C", "#7C9EE0", "#7CD8A8", "#E0B17C", "#9C7CE0",
        "#7CC4E0", "#E07CC1", "#A8E07C", "#E09C7C", "#7C7CE0",
    ]
    h = sum(ord(c) for c in name)
    return palette[h % len(palette)]


def render_json(messages: Iterable[ChatMessage]) -> str:
    """Return a JSON string of the parsed chat."""
    return json.dumps(
        [m.to_dict() for m in messages],
        ensure_ascii=False,
        indent=2,
    )


def _render_message_html(msg: ChatMessage, owner_name: str) -> str:
    body = html.escape(msg.body).replace("\n", "<br>")
    ts = msg.timestamp.strftime(_TS_FORMAT)

    if msg.system:
        return (
            f'<div class="system"><span>{body}</span></div>'
        )

    mine = msg.sender == owner_name
    cls = "bubble me" if mine else "bubble them"
    avatar = (
        '<div class="avatar empty"></div>'
        if mine
        else f'<div class="avatar" style="background:{_avatar_color(msg.sender)}">'
        f'{_initials(msg.sender)}</div>'
    )
    return (
        f'<div class="row {"me" if mine else "them"}">{avatar}'
        f'<div class="{cls}">'
        f'<div class="sender">{html.escape(msg.sender)}</div>'
        f'<div class="body">{body}</div>'
        f'<div class="meta">{ts}</div>'
        f'</div></div>'
    )


_HTML_TEMPLATE = """<!doctype html>
<html lang="en"><head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<style>
:root {{
  --bg: linear-gradient(#dcd9cf, #e3dfd2);
  --panel: #efeae2;
  --me: #d9fdd3;
  --them: #ffffff;
}}
* {{ box-sizing: border-box; }}
body {{
  margin: 0;
  font-family: -apple-system, Segoe UI, Helvetica, Arial, sans-serif;
  background: var(--bg);
}}
.window {{
  max-width: 720px;
  margin: 0 auto;
  background: var(--panel);
  height: 100vh;
  display: flex;
  flex-direction: column;
  border-left: 1px solid #c5c0b6;
  border-right: 1px solid #c5c0b6;
}}
.header {{
  background: #008069; color: #fff; padding: 10px 16px;
  display: flex; align-items: center; gap: 12px; position: sticky; top: 0;
}}
.header .avatar {{
  width: 38px; height: 38px; border-radius: 50%;
  background: rgba(255,255,255,.25);
  display: grid; place-items: center; font-weight: 600;
}}
.header h1 {{ font-size: 16px; margin: 0; font-weight: 500; }}
.header .sub {{ font-size: 12px; opacity: .85; }}
.scroll {{ flex: 1; overflow-y: auto; padding: 16px 0; }}
.row {{ display: flex; gap: 10px; margin: 4px 16px; align-items: flex-end; }}
.row.me {{ justify-content: flex-end; }}
.avatar {{
  width: 34px; height: 34px; border-radius: 50%;
  color: #fff; flex: 0 0 34px;
  display: grid; place-items: center;
  font-size: 13px; font-weight: 600;
}}
.avatar.empty {{ visibility: hidden; }}
.bubble {{
  max-width: 70%; padding: 8px 11px 6px; border-radius: 8px;
  box-shadow: 0 1px 0.5px rgba(0,0,0,.13);
  word-wrap: break-word; word-break: break-word;
  position: relative; font-size: 14px; line-height: 1.4;
}}
.bubble.me {{ background: var(--me); }}
.bubble.them {{ background: var(--them); }}
.bubble .sender {{
  font-size: 12px; color: #008069; font-weight: 600; margin-bottom: 2px;
}}
.bubble.them .sender {{ color: #128c7e; }}
.bubble .meta {{
  font-size: 10px; color: #66777b; text-align: right; margin-top: 3px;
}}
.system {{
  text-align: center; margin: 6px 0;
}}
.system span {{
  background: #fff; color: #54656f; font-size: 12px;
  padding: 6px 12px; border-radius: 8px; box-shadow: 0 1px 0.5px rgba(0,0,0,.13);
  display: inline-block;
}}
.footer {{
  padding: 8px 16px; background: #f0f0f0; font-size: 11px;
  color: #66777f; text-align: center; border-top: 1px solid #ddd6c5;
}}
@media print {{
  .window, .scroll {{ height: auto; overflow: visible; }}
  .header {{ position: static; }}
}}
</style>
</head>
<body>
<div class="window">
  <div class="header">
    <div class="avatar">{avatar}</div>
    <div>
      <h1>{chat_name}</h1>
      <div class="sub">{sub_title}</div>
    </div>
  </div>
  <div class="scroll">
{messages_html}
  </div>
  <div class="footer">
    Exported offline with WhatsApp-Chat-Exporter &middot; {n} messages &middot; {timestamp}
  </div>
</div>
</body>
</html>
"""


def render_html(
    messages: Iterable[ChatMessage],
    *,
    chat_name: str = "WhatsApp Chat",
    owner_name: str = "",
) -> str:
    """Build a self-contained HTML document mirroring the WhatsApp Web UI.

    Args:
        messages: Iterable of ChatMessage objects.
        chat_name: Title shown in the header bar.
        owner_name: Sender name used to recognised "you" bubbles.
                    Auto-detected if empty (the most frequent sender).

    Returns:
        The full HTML document as a string.
    """
    messages = list(messages)
    if not owner_name and messages:
        senders = [m.sender for m in messages if not m.system and m.sender]
        if senders:
            # Most-frequent sender is treated as the "owner"
            owner_name = max(set(senders), key=senders.count)

    rows = "\n".join(
        _render_message_html(m, owner_name) for m in messages
    )
    return _HTML_TEMPLATE.format(
        title=html.escape(chat_name),
        avatar=_initials(chat_name),
        chat_name=html.escape(chat_name),
        sub_title=html.escape(
            f"{len(messages)} messages"
            + (f" · you are {owner_name}" if owner_name else "")
        ),
        messages_html=rows,
        n=len(messages),
        timestamp=datetime.now().strftime("%Y-%m-%d %H:%M"),
    )


def render_pdf(
    messages: Iterable[ChatMessage],
    output_path: Union[str, Path],
    *,
    chat_name: str = "WhatsApp Chat",
    owner_name: str = "",
) -> Optional[Path]:
    """Produce a PDF from the WhatsApp-style HTML using weasyprint.

    Returns None if weasyprint is not installed.
    """
    try:
        from weasyprint import HTML
    except ImportError:
        return None

    html_doc = render_html(
        messages, chat_name=chat_name, owner_name=owner_name
    )
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    HTML(string=html_doc).write_pdf(str(output_path))
    return output_path
