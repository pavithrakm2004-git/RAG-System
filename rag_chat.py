
import os
from dotenv import load_dotenv
from pinecone import Pinecone
from google import genai
from google.genai import types

# --------------------------------------------------
# 1. Load API keys
# --------------------------------------------------

load_dotenv()

pinecone_key = os.getenv("PINECONE_API_KEY")
gemini_key = os.getenv("GEMINI_API_KEY")

if not pinecone_key:
    raise ValueError("Pinecone API key not found!")

if not gemini_key:
    raise ValueError("Gemini API key not found!")

# --------------------------------------------------
# 2. Connect to Pinecone and Gemini
# --------------------------------------------------

INDEX_NAME = "rag-research-papers-gemini"

pc = Pinecone(api_key=pinecone_key)
index = pc.Index(INDEX_NAME)

gemini_client = genai.Client(api_key=gemini_key)

print("Connected to Gemini and Pinecone!")

# --------------------------------------------------
# 3. RAG function
# --------------------------------------------------

def answer_question(question):

    question = question.strip()

    if not question:
        raise ValueError("Please enter a question.")

    # Generate question embedding using Gemini
    response = gemini_client.models.embed_content(
        model="gemini-embedding-001",
        contents=question,
        config=types.EmbedContentConfig(
            task_type="RETRIEVAL_QUERY",
            output_dimensionality=768
        )
    )

    query_embedding = response.embeddings[0].values

    # Retrieve the 5 most relevant chunks
    results = index.query(
        vector=query_embedding,
        top_k=5,
        include_metadata=True
    )

    if not results.matches:
        return "No relevant information was found.", []

    # Prepare retrieved context
    context_parts = []
    sources = []

    for i, match in enumerate(results.matches, start=1):

        metadata = match.metadata or {}

        text = metadata.get("text", "")
        source = metadata.get("source", "Unknown source")

        if not text:
            continue

        context_parts.append(
            f"[Source {i}: {source}]\n{text}"
        )

        if source not in sources:
            sources.append(source)

    if not context_parts:
        return "No readable information was retrieved.", []

    context = "\n\n".join(context_parts)

    # Prepare prompt for Gemini
    prompt = f"""
You are a research assistant.

Answer the user's question using ONLY the
information provided in the research paper excerpts below.

Instructions:
1. Give a clear and simple answer.
2. Do not invent facts or unsupported information.
3. If the provided information is insufficient,
   clearly say so.
4. Mention source labels such as [Source 1]
   when supporting your answer.

RESEARCH PAPER EXCERPTS:

{context}

USER QUESTION:
{question}

ANSWER:
"""

    # Generate answer using Gemini
    answer_response = gemini_client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )

    return answer_response.text, sources
