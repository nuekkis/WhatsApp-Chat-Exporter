"""Tests for the WhatsApp export .txt parser."""

from datetime import datetime

import pytest

from wa_exporter import parser


def test_parse_android_export_counts_tensors(android_export):
    msgs = parser.parse_chat(android_export)
    # 1 system + 8 plain messages (the multiline block stays as one message)
    assert len(msgs) == 9
    assert msgs[0].system is True
    assert msgs[1].sender == "Alice"
    assert msgs[2].sender == "Bob"


def test_parse_first_message_is_system(android_export):
    msgs = parser.parse_chat(android_export)
    assert msgs[0].system
    assert "end-to-end encrypted" in msgs[0].body


def test_parse_multiline_body(android_export):
    msgs = parser.parse_chat(android_export)
    multiline = next(m for m in msgs if not m.system and "Important context" in m.body)
    assert "Second point" in multiline.body
    assert "Third point" in multiline.body


def test_timestamps_parsed_correctly(android_export):
    msgs = parser.parse_chat(android_export)
    first = next(m for m in msgs if m.sender == "Alice")
    assert first.timestamp == datetime(2023, 12, 21, 14, 31)


def test_parse_ios_export(ios_export):
    msgs = parser.parse_chat(ios_export)
    assert len(msgs) == 3
    assert msgs[0].sender == "Alice"
    assert msgs[0].timestamp == datetime(2023, 12, 21, 14, 30)


def test_parse_empty_file(empty_export):
    msgs = parser.parse_chat(empty_export)
    assert msgs == []


def test_parse_missing_file_raises(tmp_path):
    with pytest.raises(FileNotFoundError):
        # `source is str/Path` only resolves to read if .exists(); the
        # function falls back to line-splitting, so give it a Path that
        # won't exist to trigger FileNotFoundError via our own guard.
        from wa_exporter.exporter import export
        export(tmp_path / "nope.txt", tmp_path / "out", quiet=True)


def test_parse_accepts_iterable():
    lines = [
        "21/12/2023, 14:30 - Alice: Hello",
        "21/12/2023, 14:31 - Bob: Hi",
    ]
    msgs = parser.parse_chat(lines)
    assert len(msgs) == 2
    assert msgs[0].body == "Hello"


def test_parse_accepts_raw_string():
    raw = "21/12/2023, 14:30 - Alice: Hello\n21/12/2023, 14:31 - Bob: Hi"
    msgs = parser.parse_chat(raw)
    assert len(msgs) == 2


def test_system_messages_detected_by_marker():
    raw = "21/12/2023, 14:30 - Alice: Security code changed. Tap for more info."
    msgs = parser.parse_chat(raw)
    assert msgs[0].system


def test_chat_message_to_dict(android_export):
    msgs = parser.parse_chat(android_export)
    d = msgs[1].to_dict()
    assert d["sender"] == "Alice"
    assert d["system"] is False
    assert "timestamp" in d


def test_iter_messages(android_export):
    n = 0
    for _ in parser.iter_messages(android_export):
        n += 1
    assert n == 9
