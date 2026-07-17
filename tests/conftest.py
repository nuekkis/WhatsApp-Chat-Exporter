"""Pytest fixtures: build synthetic WhatsApp exports in different locales."""

from pathlib import Path

import pytest


SAMPLE_ANDROID_TXT = """\
21/12/2023, 14:30 - Messages and calls are end-to-end encrypted. No one outside of this chat, not even WhatsApp, can read or listen to them.
21/12/2023, 14:31 - Alice: Hey, did you finish the report?
21/12/2023, 14:31 - Bob: Almost — give me 5 minutes.
21/12/2023, 14:32 - Alice: No rush, just checking in.

21/12/2023, 14:35 - Bob: Done! Sent you the draft.
21/12/2023, 14:36 - Bob: Let me know if anything looks off.
21/12/2023, 14:40 - Alice: Looks great. Couple of small notes.

01. Important context
02. Second point

03. Third point
21/12/2023, 14:42 - Alice: I'll fix them on my end too.
21/12/2023, 15:00 - Bob: Perfect 👍
"""

SAMPLE_IOS_TXT = """\
[21/12/2023, 14:30] Alice: Hey you!
[21/12/2023, 14:31] Bob: Hi
[21/12/2023, 14:32] Alice: Did you finish?
"""

SAMPLE_EMPTY_TXT = ""


@pytest.fixture
def android_export(tmp_path: Path) -> Path:
    p = tmp_path / "android_chat.txt"
    p.write_text(SAMPLE_ANDROID_TXT, encoding="utf-8")
    return p


@pytest.fixture
def ios_export(tmp_path: Path) -> Path:
    p = tmp_path / "ios_chat.txt"
    p.write_text(SAMPLE_IOS_TXT, encoding="utf-8")
    return p


@pytest.fixture
def empty_export(tmp_path: Path) -> Path:
    p = tmp_path / "empty.txt"
    p.write_text(SAMPLE_EMPTY_TXT, encoding="utf-8")
    return p
