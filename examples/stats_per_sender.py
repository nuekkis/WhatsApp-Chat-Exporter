"""Example: parse a WhatsApp export, iterate messages, count per sender."""

from collections import Counter

from wa_exporter import parse_chat


def main():
    msgs = parse_chat("chat.txt")
    by_sender = Counter(m.sender or "(system)" for m in msgs)
    print(f"Total messages: {len(msgs)}")
    for sender, n in by_sender.most_common():
        print(f"  {sender:20s} {n}")


if __name__ == "__main__":
    main()
