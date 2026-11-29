
from pathlib import Path
import csv
import re

INPUT_FOLDER = Path("extracted_text")
OUTPUT_FOLDER = Path("chunks")

OUTPUT_FOLDER.mkdir(exist_ok=True)

CHUNK_SIZE = 400
CHUNK_OVERLAP = 80

all_chunks = []


def clean_document(text):
    # Separate the document into individual pages
    pages = re.split(r"--- Page \d+ ---", text)

    cleaned_pages = []
    references_found = False

    for page in pages:
        page = page.strip()

        if not page:
            continue

        # Once References/Bibliography starts,
        # ignore this page and every page after it
        if references_found:
            break

        # Detect the beginning of References/Bibliography
        references = re.search(
            r"(?im)^\s*(References|Bibliography)\s*$",
            page
        )

        if references:
            references_found = True

            # Keep only text before the references heading
            page = page[:references.start()].strip()

        # Skip table-of-contents pages
        if re.search(r"(?im)^\s*Contents\s*$", page):
            continue

        if page:
            cleaned_pages.append(page)

    return "\n".join(cleaned_pages)


def create_chunks(text, chunk_size, overlap):
    words = text.split()
    chunks = []

    start = 0

    while start < len(words):
        end = start + chunk_size
        chunk_words = words[start:end]

        if len(chunk_words) >= 80:
            chunks.append(" ".join(chunk_words))

        if end >= len(words):
            break

        start = end - overlap

    return chunks


print("=" * 55)
print("CLEANED DOCUMENT CHUNKING")
print("=" * 55)

text_files = sorted(INPUT_FOLDER.glob("*.txt"))

for file_path in text_files:

    original_text = file_path.read_text(encoding="utf-8")

    cleaned_text = clean_document(original_text)

    chunks = create_chunks(
        cleaned_text,
        CHUNK_SIZE,
        CHUNK_OVERLAP
    )

    print(f"\nPaper: {file_path.name}")
    print(f"Original words: {len(original_text.split())}")
    print(f"Cleaned words: {len(cleaned_text.split())}")
    print(f"Chunks created: {len(chunks)}")

    for index, chunk in enumerate(chunks, start=1):
        all_chunks.append({
            "chunk_id": f"{file_path.stem}_chunk_{index}",
            "source": file_path.name,
            "chunk_number": index,
            "word_count": len(chunk.split()),
            "text": chunk
        })


output_file = OUTPUT_FOLDER / "all_chunks.csv"

with open(output_file, "w", encoding="utf-8", newline="") as file:

    fieldnames = [
        "chunk_id",
        "source",
        "chunk_number",
        "word_count",
        "text"
    ]

    writer = csv.DictWriter(file, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(all_chunks)


print("\n" + "=" * 55)
print("CLEANED CHUNKING COMPLETED")
print("=" * 55)

print(f"Total papers: {len(text_files)}")
print(f"Total cleaned chunks: {len(all_chunks)}")
print(f"Saved to: {output_file}")
