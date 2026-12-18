
import os
import csv
import time

from dotenv import load_dotenv
from pinecone import Pinecone
from google import genai
from google.genai import types

# 1. Load API keys
load_dotenv()

pinecone_key = os.getenv("PINECONE_API_KEY")
gemini_key = os.getenv("GEMINI_API_KEY")

if not pinecone_key or not gemini_key:
    raise ValueError("API keys missing from .env file!")

# 2. Connect to services
gemini_client = genai.Client(api_key=gemini_key)

INDEX_NAME = "rag-research-papers-gemini"

pc = Pinecone(api_key=pinecone_key)
index = pc.Index(INDEX_NAME)

print("Connected to Gemini and Pinecone!")

# 3. Read chunks
CHUNKS_FILE = "chunks/all_chunks.csv"

with open(CHUNKS_FILE, "r", encoding="utf-8") as file:
    records = list(csv.DictReader(file))

if not records:
    raise ValueError("No chunks found!")

print("Total chunks:", len(records))

# 4. Upload missing chunks only
BATCH_SIZE = 10
uploaded_count = 0
skipped_count = 0

print("\nChecking existing vectors...")

for start in range(0, len(records), BATCH_SIZE):

    batch = records[start:start + BATCH_SIZE]

    # Check which IDs already exist
    ids = [row["chunk_id"] for row in batch]
    existing = index.fetch(ids=ids)

    existing_ids = set(existing.vectors.keys())

    missing_records = [
        row for row in batch
        if row["chunk_id"] not in existing_ids
    ]

    skipped_count += len(existing_ids)

    if not missing_records:
        print(f"Batch {start + 1}: Already uploaded. Skipping.")
        continue

    texts = [row["text"] for row in missing_records]

    print(f"\nGenerating embeddings for {len(texts)} chunks...")

    # 5. Handle Gemini rate limits
    while True:
        try:
            response = gemini_client.models.embed_content(
                model="gemini-embedding-001",
                contents=texts,
                config=types.EmbedContentConfig(
                    task_type="RETRIEVAL_DOCUMENT",
                    output_dimensionality=768
                )
            )
            break

        except Exception as error:
            error_message = str(error)

            if "429" in error_message or "RESOURCE_EXHAUSTED" in error_message:
                print("Gemini rate limit reached.")
                print("Waiting 65 seconds before retrying...")
                time.sleep(65)
            else:
                raise

    # 6. Prepare Pinecone vectors
    vectors = []

    for row, embedding in zip(
        missing_records, response.embeddings
    ):

        vectors.append({
            "id": row["chunk_id"],
            "values": embedding.values,
            "metadata": {
                "text": row["text"],
                "source": row["source"],
                "chunk_number": int(row["chunk_number"]),
                "word_count": int(row["word_count"])
            }
        })

    # 7. Upload
    index.upsert(vectors=vectors)

    uploaded_count += len(vectors)

    print(
        f"Uploaded this run: {uploaded_count} | "
        f"Already present: {skipped_count}"
    )

    time.sleep(2)

# 8. Verify final upload
print("\nVerifying Pinecone upload...")

for attempt in range(60):
    time.sleep(3)
    final_stats = index.describe_index_stats()

    if final_stats.total_vector_count == len(records):
        break
else:
    raise RuntimeError(
        f"Expected {len(records)} vectors, "
        f"but found {final_stats.total_vector_count}"
    )

print("\n" + "=" * 45)
print("GEMINI EMBEDDING UPLOAD COMPLETED!")
print("=" * 45)

print("Index:", INDEX_NAME)
print("Total vectors:", final_stats.total_vector_count)
print("Dimensions:", final_stats.dimension)
print("Newly uploaded:", uploaded_count)
print("Already present:", skipped_count)
print("=" * 45)
