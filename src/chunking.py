from pathlib import Path


def split_long_text(text, max_chars=800, overlap=100):
    """Split long text into smaller parts.

    Overlap means the end of one part appears again at the start
    of the next part. This helps when an important sentence is
    cut between two chunks.
    """
    text = text.strip()
    if len(text) <= max_chars:
        return [text]

    parts = []
    start = 0

    while start < len(text):
        end = start + max_chars

        if end >= len(text):
            parts.append(text[start:].strip())
            break

        # Try to cut at a space, not in the middle of a word.
        cut = text.rfind(" ", start, end)
        if cut <= start:
            cut = end

        parts.append(text[start:cut].strip())
        start = max(cut - overlap, start + 1)

    return [part for part in parts if part]


def chunk_markdown_file(file_path):
    """Read one Markdown runbook and return chunks with metadata."""
    file_path = Path(file_path)
    text = file_path.read_text(encoding="utf-8")

    sections = []
    current_heading = "General"
    current_lines = []

    for line in text.splitlines():
        if line.startswith("## "):
            if current_lines:
                sections.append((current_heading, "\n".join(current_lines).strip()))
            current_heading = line.replace("## ", "", 1).strip()
            current_lines = []
        elif line.startswith("# "):
            # The main title is useful, but it is not a chunk by itself.
            continue
        else:
            current_lines.append(line)

    if current_lines:
        sections.append((current_heading, "\n".join(current_lines).strip()))

    chunks = []
    for heading, section_text in sections:
        if not section_text:
            continue

        for part in split_long_text(section_text):
            # We keep heading inside text because it gives context
            # to the embedding model during search.
            chunk_text = f"{heading}\n{part}"
            chunks.append(
                {
                    "text": chunk_text,
                    "source": file_path.name,
                    "heading": heading,
                }
            )

    return chunks


def chunk_all_runbooks(folder_path):
    """Read every Markdown file in the runbooks folder."""
    folder = Path(folder_path)
    all_chunks = []

    for file_path in sorted(folder.glob("*.md")):
        all_chunks.extend(chunk_markdown_file(file_path))

    return all_chunks


if __name__ == "__main__":
    chunks = chunk_all_runbooks("data/runbooks")
    print(f"Total chunks: {len(chunks)}")

    for chunk in chunks[:3]:
        print("\n---")
        print("Source:", chunk["source"])
        print("Heading:", chunk["heading"])
        print(chunk["text"][:200])
