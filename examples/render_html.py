"""Example: render a single HTML archive from a WhatsApp export."""

from wa_exporter import export

written = export(
    "chat.txt",
    output_dir="output",
    # fmt=["html", "json", "pdf"]   # add "pdf" if weasyprint is installed
    fmt=["html", "json"],
    chat_name="My Chat",
)
print(written)
