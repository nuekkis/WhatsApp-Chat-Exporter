"""Parser for the WhatsApp "Export chat" .txt format.

WhatsApp writes exported chats in two closely related formats:

  * 12-hour (default in many locales):
        21/12/2023, 14:30 - Alice: Hello!

  * 24-hour:
        21/12/2023, 14:30 - Bob: Hi

On iOS the sender is sometimes embedded without a leading dash:

        [21/12/2023, 14:30] Alice: Hello!

This parser is intentionally permissive and accepts all of the above
plus the more common locales (DD/MM/YYYY and MM/DD/YYYY). It recognises
system messages (encryption notices, group changes, missed calls, …)
and stores them as `system=True` messages.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, asdict
from datetime import datetime
from pathlib import Path
from typing import Iterable, Iterator, Optional, Union

# A line that *starts* a new message. We try several locale layouts.
# The "separator"(` - ` or `] `)and the trailing colon after the sender
# name distinguish multi-line message bodies from new messages.
_DATE_LOCALE_PATTERNS = [
    # DD/MM/YYYY, 24h   21/12/2023, 14:30 - Alice: Hi
    re.compile(
        r"^(?P<d>\d{2})/(?P<m>\d{2})/(?P<y>\d{2,4}),\s+"
        r"(?P<H>\d{1,2}):(?P<M>\d{2})(?:\s*(?P<a>[APap][Mm]))?\s+[-]\s*"
        r"(?P<sender>[^:]+):\s*(?P<body>.*)$"
    ),
    # DD/MM/YYYY, 24h   21/12/2023, 14:30 - Alice: System style
    re.compile(
        r"^(?P<d>\d{2})/(?P<m>\d{2})/(?P<y>\d{2,4}),\s+"
        r"(?P<H>\d{1,2}):(?P<M>\d{2})\s+[-]\s*"
        r"(?P<system>.*[^\n]*)$"
    ),
    # iPhone format:    [21/12/2023, 14:30] Alice: Hi
    re.compile(
        r"^\[(?P<d>\d{2})/(?P<m>\d{2})/(?P<y>\d{2,4}),\s+"
        r"(?P<H>\d{1,2}):(?P<M>\d{2})(?:\s*(?P<a>[APap][Mm]))?\]\s*"
        r"(?P<sender>[^:]+):\s*(?P<body>.*)$"
    ),
    # American MM/DD/YYYY fallback
    re.compile(
        r"^(?P<m>\d{2})/(?P<d>\d{2})/(?P<y>\d{2,4}),\s+"
        r"(?P<H>\d{1,2}):(?P<M>\d{2})(?:\s*(?P<a>[APap][Mm]))?\s+[-]\s*"
        r"(?P<sender>[^:]+):\s*(?P<body>.*)$"
    ),
]

# Markers for system / status messages
_SYSTEM_MARKERS = (
    "Messages and calls are end-to-end encrypted",
    "added",
    "removed",
    "changed the subject",
    "changed this group",
    "changed to",
    "You were added",
    "You created this group",
    "Missed voice call",
    "Missed video call",
    "Voice call",
    "Video call",
    "Security code changed",
    "is a contact in this phone",
    "Tap to add a contact",
    "Today",
    "Yesterday",
)


@dataclass
class ChatMessage:
    """A single parsed WhatsApp message line.

    Attributes:
        timestamp: When the message was sent.
        sender: Display name of the sender, or "" for system events.
        body: Message text (may span multiple physical lines).
        system: True if this is a system / status message.
    """

    timestamp: datetime
    sender: str
    body: str
    system: bool = False

    def to_dict(self) -> dict:
        d = asdict(self)
        d["timestamp"] = self.timestamp.isoformat(sep=" ", timespec="minutes")
        return d


def _parse_datetime(match: re.Match) -> datetime:
    """Convert a regex match's date+time groups into a datetime."""
    year = match.group("y")
    year = year if len(year) == 4 else f"20{year}"
    hour = int(match.group("H"))
    minute = int(match.group("M"))
    if match.groupdict().get("a"):
        ampm = match.group("a").upper()
        if ampm == "PM" and hour != 12:
            hour += 12
        elif ampm == "AM" and hour == 12:
            hour = 0
    return datetime(
        year=int(year),
        month=int(match.group("m")),
        day=int(match.group("d")),
        hour=hour,
        minute=minute,
    )


def _is_system_line(text: str) -> bool:
    snippet = text.strip()
    return any(snippet.startswith(marker) for marker in _SYSTEM_MARKERS)


def parse_chat(
    source: Union[str, Path, Iterable[str]],
    *,
    encoding: str = "utf-8",
) -> list[ChatMessage]:
    """Parse a WhatsApp export and return a list of messages.

    Args:
        source: A path to a `.txt` export, an iterable of lines, or a
            raw string containing the full export.
        encoding: File encoding when source is a path.

    Returns:
        Ordered list of ChatMessage objects.
    """
    if isinstance(source, (str, Path)) and Path(source).exists():
        raw = Path(source).read_text(encoding=encoding, errors="replace")
        # Strip UTF-8 / UTF-16 BOM if present (some Windows exports have one)
        if raw and raw[0] in ("\ufeff", "\ufffe"):
            raw = raw[1:]
        lines = raw.splitlines()
    elif isinstance(source, str):
        lines = source.splitlines()
    else:
        lines = list(source)

    messages: list[ChatMessage] = []
    current: Optional[ChatMessage] = None

    for line in lines:
        if not line.strip():
            if current is not None:
                current.body += "\n"
            continue

        match = None
        for pattern in _DATE_LOCALE_PATTERNS:
            match = pattern.match(line)
            if match:
                break

        if match:
            if current is not None:
                messages.append(current)

            is_system = "system" in match.groupdict() and match.group("system")
            sender = "" if is_system else match.group("sender").strip()
            body = match.group("system") if is_system else match.group("body")
            ts = _parse_datetime(match)
            current = ChatMessage(
                timestamp=ts,
                sender=sender,
                body=body.rstrip(),
                system=bool(is_system) or _is_system_line(body or ""),
            )
        else:
            # Continuation of the previous message body (or orphan line)
            if current is None:
                current = ChatMessage(
                    timestamp=datetime.fromtimestamp(0),
                    sender="",
                    body=line.rstrip(),
                    system=True,
                )
            else:
                current.body += "\n" + line.rstrip()

    if current is not None:
        messages.append(current)

    return messages


def iter_messages(source: Union[str, Path, Iterable[str]]) -> Iterator[ChatMessage]:
    """Convenience iterator over `parse_chat`."""
    yield from parse_chat(source)
