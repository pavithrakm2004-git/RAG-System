
import os
from dotenv import load_dotenv
from sentence_transformers import SentenceTransformer
from pinecone import Pinecone
from google import genai

# ==========================================
# 1. LOAD API KEYS
# ==========================================

load_dotenv()

pinecone_key = os.getenv("PINECONE_API_KEY")
gemini_key = os.getenv("GEMINI_API_KEY")

if not pinecone_key or not gemini_key:
    raise ValueError("API keys not found. Check your .env file.")

# ==========================================
# 2. CONNECT TO PINECONE AND GEMINI
# ==========================================

pc = Pinecone(api_key=pinecone_key)
index = pc.Index("rag-research-papers")

gemini_client = genai.Client(api_key=gemini_key)

# ==========================================
# 3. LOAD EMBEDDING MODEL
# ==========================================

print("Loading embedding model...")

embedding_model = SentenceTransformer("all-MiniLM-L6-v2")

MODEL_NAME = "gemini-3.5-flash-lite"

# ==========================================
# 4. GENERATE NON-RAG ANSWER
# ==========================================

def get_non_rag_answer(question):

    prompt = f"""
You are a helpful research assistant.

Answer the following question using your
general knowledge only.

Do not access external documents.

Question: {question}

Answer:
"""

    response = gemini_client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt
    )

    return response.text


# ==========================================
# 5. GENERATE RAG ANSWER
# ==========================================

def get_rag_answer(question):

    # Convert question into embedding
    query_embedding = embedding_model.encode(
        question
    ).tolist()

    # Retrieve relevant document chunks
    results = index.query(
        vector=query_embedding,
        top_k=5,
        include_metadata=True
    )

    context_parts = []
    sources = []

    for i, match in enumerate(results.matches, start=1):

        metadata = match.metadata or {}

        text = metadata.get("text", "")
        source = metadata.get("source", "Unknown")

        if not text:
            continue

        context_parts.append(
            f"[Source {i}: {source}]\n{text}"
        )

        if source not in sources:
            sources.append(source)

    if not context_parts:
        return "No relevant document information found.", []

    context = "\n\n".join(context_parts)

    prompt = f"""
You are a research assistant.

Answer the question using ONLY the
research paper excerpts provided below.

Instructions:
1. Give a clear and simple answer.
2. Do not invent facts.
3. If the information is insufficient,
   clearly mention that.
4. Include source references in your answer.

RESEARCH PAPER EXCERPTS:

{context}

QUESTION:
{question}

ANSWER:
"""

    response = gemini_client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt
    )

    return response.text, sources


# ==========================================
# 6. RUN COMPARISON
# ==========================================

print("\n" + "=" * 65)
print("          RAG VS NON-RAG COMPARISON")
print("=" * 65)

question = input("\nEnter your research question: ").strip()

if not question:
    raise ValueError("Please enter a question.")

print("\nGenerating NON-RAG answer...")

non_rag_answer = get_non_rag_answer(question)

print("Generating RAG answer...")

rag_answer, sources = get_rag_answer(question)

# ==========================================
# 7. DISPLAY RESULTS
# ==========================================

print("\n" + "=" * 65)
print("                 NON-RAG ANSWER")
print("=" * 65)

print(non_rag_answer)

print("\n" + "=" * 65)
print("                   RAG ANSWER")
print("=" * 65)

print(rag_answer)

print("\n" + "=" * 65)
print("               RAG RETRIEVED SOURCES")
print("=" * 65)

for source in sources:
    print("-", source)

print("\n" + "=" * 65)
print("             COMPARISON COMPLETED")
print("=" * 65)
