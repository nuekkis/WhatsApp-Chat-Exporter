"""Tests for renderer and exporter modules."""

import json
from pathlib import Path

import pytest

from wa_exporter import exporter, renderer
from wa_exporter.cli import main


def test_render_html_produces_valid_document(android_export):
    from wa_exporter import parser
    msgs = parser.parse_chat(android_export)
    html = renderer.render_html(msgs, chat_name="Friends", owner_name="Alice")
    assert html.startswith("<!doctype html>")
    assert "Friends" in html
    # Each non-system message must produce a bubble (8 = 9 - 1 system msg)
    assert html.count('class="bubble') >= 8


def test_render_html_requires_no_external_resources(android_export):
    from wa_exporter import parser
    msgs = parser.parse_chat(android_export)
    html = renderer.render_html(msgs, chat_name="X", owner_name="Alice")
    # No external http(s) links in CSS or <link>/<script src=...> tags
    assert 'http:// lady' not in html
    assert '<link' not in html
    assert '<script src=' not in html


def test_render_json_is_valid(android_export):
    from wa_exporter import parser
    msgs = parser.parse_chat(android_export)
    text = renderer.render_json(msgs)
    parsed = json.loads(text)
    assert isinstance(parsed, list)
    assert parsed[0]["sender"] == ""  # system message
    assert parsed[1]["sender"] == "Alice"


def test_render_html_auto_detects_owner(android_export):
    from wa_exporter import parser
    msgs = parser.parse_chat(android_export)
    html = renderer.render_html(msgs, chat_name="Autodetect", owner_name="")
    # Bob is most-frequent -> flagged as "me" somewhere
    assert 'class="bubble me"' in html


def test_export_html_json(android_export, tmp_path):
    out_dir = tmp_path / "out"
    written = exporter.export(
        android_export, out_dir, fmt=["html", "json"], quiet=True
    )
    assert "html" in written
    assert "json" in written
    assert written["html"].exists()
    assert written["json"].exists()
    assert written["html"].read_text(encoding="utf-8").startswith("<!doctype")
    json.loads(written["json"].read_text(encoding="utf-8"))


def test_export_pdf_without_weasyprint_skipped(android_export, tmp_path):
    written = exporter.export(
        android_export, tmp_path / "out", fmt=["pdf"], quiet=True
    )
    # If weasyprint is installed, we'll get the file; if not, the key is absent.
    assert "pdf" not in written or written["pdf"].exists()


def test_export_missing_input_raises(tmp_path):
    with pytest.raises(FileNotFoundError):
        exporter.export(
            tmp_path / "missing.txt", tmp_path / "out", quiet=True
        )


def test_export_outputs_slug_filename(android_export, tmp_path):
    written = exporter.export(
        android_export, tmp_path / "out",
        chat_name="My Cool Chat!", fmt=["json"], quiet=True,
    )
    fn = written["json"].name
    assert " " not in fn
    assert "!" not in fn


def test_cli(android_export, tmp_path):
    out = str(tmp_path / "out")
    args = [str(android_export), "-o", out, "-f", "html", "json", "--quiet"]
    rc = main(args)
    assert rc == 0
    # Input file is android_chat.txt -> slug keeps underscores
    assert (Path(out) / "android_chat.html").exists()
    assert (Path(out) / "android_chat.json").exists()


def test_cli_missing_file_exits_nonzero(tmp_path):
    out = str(tmp_path / "out")
    args = [str(tmp_path / "nope.txt"), "-o", out, "--quiet"]
    rc = main(args)
    assert rc == 1


def test_cli_version(capsys):
    with pytest.raises(SystemExit):
        main(["--version"])
