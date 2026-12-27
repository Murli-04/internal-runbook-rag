import sys
from pathlib import Path


sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from chunking import chunk_markdown_file, split_long_text


def test_heading_split_and_metadata(tmp_path):
    runbook = tmp_path / "vpn.md"
    runbook.write_text(
        "# VPN\n\n## First checks\nCheck internet.\n\n## Escalation\nCall network team.",
        encoding="utf-8",
    )

    chunks = chunk_markdown_file(runbook)

    assert len(chunks) == 2
    assert chunks[0]["source"] == "vpn.md"
    assert chunks[0]["heading"] == "First checks"
    assert "Check internet" in chunks[0]["text"]


def test_long_text_splits_into_parts():
    text = "word " * 300
    parts = split_long_text(text, max_chars=800, overlap=100)

    assert len(parts) > 1
    assert all(len(part) <= 800 for part in parts)
