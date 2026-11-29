
import os
import csv
import time

from dotenv import load_dotenv
from sentence_transformers import SentenceTransformer
from pinecone import Pinecone

# --------------------------------------------------
# 1. Load API key
# --------------------------------------------------

load_dotenv()

api_key = os.getenv("PINECONE_API_KEY")

if not api_key:
    raise ValueError("Pinecone API key not found in .env file")

# --------------------------------------------------
# 2. Connect to existing Pinecone index
# --------------------------------------------------

INDEX_NAME = "rag-research-papers"

pc = Pinecone(api_key=api_key)
index = pc.Index(INDEX_NAME)

print("Connected to Pinecone!")

# --------------------------------------------------
# 3. Read cleaned chunks
# --------------------------------------------------

CHUNKS_FILE = "chunks/all_chunks.csv"

with open(CHUNKS_FILE, "r", encoding="utf-8") as file:
    reader = csv.DictReader(file)
    records = list(reader)

if not records:
    raise ValueError("No chunks found. Upload cancelled.")

print(f"\nCleaned chunks loaded: {len(records)}")

# --------------------------------------------------
# 4. Check existing Pinecone vectors
# --------------------------------------------------

stats = index.describe_index_stats()

print("\nExisting vectors:", stats.total_vector_count)

# This script is designed for the default namespace only.
namespaces = stats.namespaces or {}

if any(name not in ("", "__default__") for name in namespaces):
    raise RuntimeError(
        "Additional Pinecone namespaces detected. "
        "Upload cancelled to protect existing data."
    )

# --------------------------------------------------
# 5. Remove old vectors
# --------------------------------------------------

print("\nRemoving old vectors from the default namespace...")

if stats.total_vector_count > 0:
    index.delete(delete_all=True)

    # Wait until old vectors are deleted
    for attempt in range(60):

        time.sleep(3)

        current_stats = index.describe_index_stats()

        if current_stats.total_vector_count == 0:
            break

    else:
        raise RuntimeError(
            "Old vectors were not fully deleted. "
            "Please check Pinecone before continuing."
        )

print("Old vectors deleted successfully!")

# --------------------------------------------------
# 6. Load embedding model
# --------------------------------------------------

print("\nLoading embedding model...")

model = SentenceTransformer("all-MiniLM-L6-v2")

print("Embedding model loaded!")

# --------------------------------------------------
# 7. Generate embeddings and upload
# --------------------------------------------------

BATCH_SIZE = 10

print("\nGenerating embeddings and uploading...")

for start in range(0, len(records), BATCH_SIZE):

    batch = records[start:start + BATCH_SIZE]

    texts = [row["text"] for row in batch]

    embeddings = model.encode(
        texts,
        convert_to_numpy=True
    )

    vectors = []

    for row, embedding in zip(batch, embeddings):

        vectors.append({
            "id": row["chunk_id"],
            "values": embedding.tolist(),
            "metadata": {
                "text": row["text"],
                "source": row["source"],
                "chunk_number": int(row["chunk_number"]),
                "word_count": int(row["word_count"])
            }
        })

    index.upsert(vectors=vectors)

    uploaded = min(start + len(batch), len(records))

    print(f"Uploaded {uploaded}/{len(records)} chunks")

# --------------------------------------------------
# 8. Verify final upload
# --------------------------------------------------

print("\nVerifying Pinecone upload...")

for attempt in range(60):

    time.sleep(3)

    final_stats = index.describe_index_stats()

    if final_stats.total_vector_count == len(records):
        break

else:
    raise RuntimeError(
        "Final vector count does not match uploaded chunks."
    )

print("\n" + "=" * 55)
print("PINECONE UPDATE COMPLETED")
print("=" * 55)

print("Index name:", INDEX_NAME)
print("Old vectors replaced successfully")
print("New chunks uploaded:", len(records))
print("Total vectors stored:", final_stats.total_vector_count)
print("Index dimensions:", final_stats.dimension)
print("=" * 55)
