"""Command-line interface for WhatsApp-Chat-Exporter."""

import argparse
import sys
from pathlib import Path

from . import __version__
from .exporter import export


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="wa-exporter",
        description=(
            "WhatsApp-Chat-Exporter - turn a WhatsApp 'Export chat' .txt "
            "file into an offline, privacy-first HTML, JSON or PDF archive."
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Example:\n"
            "  wa-exporter chat.txt -o out/ -f html pdf --name 'Best Friends'\n"
            "\n"
            "How to get chat.txt:\n"
            "  Open the chat in WhatsApp > three dots > More > Export chat > "
            "WITHOUT MEDIA. WhatsApp gives you a .txt file - feed it here."
        ),
    )
    parser.add_argument("input", help="WhatsApp export .txt file.")
    parser.add_argument("-o", "--output-dir", required=True,
                        help="Directory where the rendered file(s) are written.")
    parser.add_argument("-f", "--format", nargs="+",
                        choices=["html", "json", "pdf"],
                        default=["html", "json"],
                        help="Output format(s) (default: html json).")
    parser.add_argument("--name", default=None,
                        help="Chat title shown in the HTML header "
                             "(default: the input file name).")
    parser.add_argument("--owner", default="",
                        help="Sender name treated as 'you' (auto-detected if empty).")
    parser.add_argument("--quiet", "-q", action="store_true",
                        help="Suppress progress messages.")
    parser.add_argument("--version", action="version",
                        version=f"WhatsApp-Chat-Exporter {__version__}")
    return parser


def main(argv=None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        written = export(
            args.input,
            args.output_dir,
            chat_name=args.name,
            owner_name=args.owner,
            fmt=args.format,
            quiet=args.quiet,
        )
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    if not args.quiet:
        for fmt, path in written.items():
            print(f"  {fmt:5s} -> {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
