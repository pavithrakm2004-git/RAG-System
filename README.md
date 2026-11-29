# RAG Research Paper Assistant

A Retrieval-Augmented Generation (RAG) research assistant that retrieves relevant information from research papers and answers questions using the content of those documents, with source references.

This project was developed as part of the **VK Internship – AI-3: RAG System (200 points)** task.

## Project Overview

The system uses Google's Gemini model and Pinecone vector database to answer questions based on a custom collection of research papers.

Instead of relying only on the language model's pretrained knowledge, the system retrieves relevant document passages and provides them as context to Gemini before generating an answer.

### Main Features

- Research paper collection and PDF text extraction
- Text cleaning and overlapping chunk generation
- Semantic embedding generation
- Cloud vector storage using Pinecone
- Similarity-based document retrieval
- Context-grounded answer generation using Gemini
- Source references for retrieved documents
- RAG vs. Non-RAG comparison

## Technologies Used

- **Python** – Core development
- **Google Gemini API** – Answer generation
- **Pinecone** – Cloud vector database
- **Sentence Transformers** – Text embedding generation
- **all-MiniLM-L6-v2** – Embedding model
- **pypdf** – PDF text extraction
- **python-dotenv** – Environment variable management

## Document Collection

The project uses five research papers related to Retrieval-Augmented Generation and Large Language Models.

- Total documents: 5 research papers
- Total document length: 130 pages
- Total cleaned chunks: 170
- Chunk size: 400 words
- Chunk overlap: 80 words

The papers cover RAG methods, retrieval strategies, hallucination, trustworthy RAG, and document question answering.

The downloaded PDFs are kept locally and are not included in the public repository. Users can download their own documents or use the provided paper collection script.

## RAG Architecture

The system follows this workflow:

1. **Document Collection** – Collect research papers in PDF format.
2. **Text Extraction** – Extract text from PDF documents using pypdf.
3. **Text Cleaning** – Remove unwanted sections such as references and contents pages.
4. **Chunking** – Split the cleaned text into 400-word chunks with 80-word overlap.
5. **Embedding Generation** – Convert text chunks into numerical vectors using all-MiniLM-L6-v2.
6. **Vector Storage** – Store embeddings and document metadata in Pinecone.
7. **Retrieval** – Retrieve the five most relevant chunks for a user's question.
8. **Generation** – Send the question and retrieved context to Gemini.
9. **Source References** – Display the names of the documents used to generate the answer.

## Technical Configuration

| Component | Configuration |
|---|---|
| Embedding model | all-MiniLM-L6-v2 |
| Embedding dimension | 384 |
| Vector database | Pinecone |
| Index name | rag-research-papers |
| Similarity metric | Cosine |
| Uploaded vectors | 170 |
| Retrieval top-k | 5 |
| LLM | Gemini 3.5 Flash Lite |

## Requirements

- Python 3.10 or later
- Pinecone API key
- Google AI Studio API key for Gemini
- Internet connection

## Setup

### 1. Clone the repository

```powershell
git clone YOUR_REPOSITORY_URL
cd RAG_Document_Chatbot
```

### 2. Create and activate a virtual environment

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```powershell
python -m pip install -r requirements.txt
```

### 4. Configure environment variables

Create a local `.env` file:

```powershell
Copy-Item .env.example .env
```

Add your API keys to `.env`:

```dotenv
PINECONE_API_KEY=your-pinecone-api-key
GEMINI_API_KEY=your-gemini-api-key
```

Never upload or share your actual API keys. The `.env` file must remain excluded from Git.

## Running the Project

Run these scripts from the project directory in the following order when setting up a new document collection.

### Step 1: Download research papers

```powershell
python download_papers.py
```

### Step 2: Extract PDF text

```powershell
python extract_text.py
```

### Step 3: Clean and chunk documents

```powershell
python chunk_documents.py
```

### Step 4: Create the Pinecone index

```powershell
python create_pinecone_index.py
```

### Step 5: Generate embeddings and upload them

```powershell
python upload_embeddings.py
```

### Step 6: Run the RAG chatbot

```powershell
python rag_chat.py
```

Enter a research question to receive an answer based on the retrieved research paper content.

## Retrieval Testing

The retrieval component was tested using the question:

**Question:** What is Retrieval-Augmented Generation and how does it work?

The system retrieved relevant chunks from the research papers, including:

- Paper 2 – A Survey on Retrieval-Augmented Text Generation for Large Language Models
- Paper 5 – Towards Trustworthy Retrieval-Augmented Generation for Large Language Models
- Paper 11 – Retrieval-Augmented Generation and Hallucination in Large Language Models

The retrieval test confirmed that relevant document passages could be retrieved from the Pinecone index.

Run the retrieval test using:

```powershell
python test_retrieval.py
```

## RAG vs. Non-RAG Comparison

A comparison experiment was conducted to evaluate the difference between a language model answering directly and a RAG system answering with retrieved research paper context.

### Experimental Question

According to the CRUD-RAG research paper, what is the reported dataset scale, and what are the four evaluation tasks included in the benchmark?

### Non-RAG Result

The language model received the question without any retrieved research paper context.

It incorrectly reported:
- Dataset scale: 10,000 data instances.
- Evaluation tasks: Creation, Reading, Updating, and Deletion.

These answers confused the benchmark's name, CRUD, with its actual evaluation tasks.

### RAG Result

The RAG system retrieved relevant passages from the research papers and generated an answer using the retrieved context.

It identified the four evaluation tasks correctly:

1. Text continuation
2. Question answering
3. Hallucination modification
4. Multi-document summarization

It also retrieved the dataset component counts reported in the paper:

| Dataset component | Count |
|---|---:|
| Text continuation | 10,728 |
| Question answering (1 document) | 3,199 |
| Question answering (2 documents) | 3,192 |
| Question answering (3 documents) | 3,189 |
| Hallucination modification | 5,130 |
| Multi-document summarization | 10,728 |
| **Total across these components** | **36,166** |
| Retrieval database (separate) | 86,834 |

The RAG system also identified the retrieved source documents:
- Paper 3 – CRUD-RAG: A Comprehensive Chinese Benchmark for Retrieval-Augmented Generation of Large Language Models
- Paper 8 – Retrieval-Augmented Generation Approach: Document Question Answering Using Large Language Model

### Comparison Summary

| Evaluation | Non-RAG | RAG |
|---|---|---|
| Uses retrieved document context | No | Yes |
| Identifies evaluation tasks | Incorrect | Correct |
| Retrieves dataset component counts | No | Yes |
| Provides retrieved source documents | No | Yes |
| Answers using the ingested research papers | No | Yes |

**Experimental observation:** In this test, the RAG system produced a more accurate and document-grounded answer than the Non-RAG system. It retrieved the relevant paper information and identified the four evaluation tasks correctly.

Run the comparison experiment using:

```powershell
python compare_rag_vs_no_rag.py
```

## Project Structure

```text
RAG_Document_Chatbot/
│
├── documents/                 # Downloaded research papers
├── extracted_text/            # Extracted text files
├── chunks/                    # Cleaned document chunks
│
├── download_papers.py         # Research paper downloader
├── extract_text.py            # PDF text extraction
├── chunk_documents.py         # Text cleaning and chunking
├── create_pinecone_index.py   # Pinecone index creation
├── upload_embeddings.py       # Embedding generation and upload
├── create_embeddings.py      # Additional embedding script
├── rag_chat.py                # Main RAG chatbot
├── test_retrieval.py          # Retrieval testing
├── compare_rag_vs_no_rag.py   # RAG vs Non-RAG comparison
├── test_gemini.py             # Gemini API testing
├── verify_pdfs.py             # PDF validation
├── verify_duplicates.py       # Duplicate verification
│
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## Security and Data Handling

- API keys are stored locally in `.env`.
- `.env` must never be committed to GitHub.
- `.env.example` contains placeholder values only.
- Downloaded research papers are excluded from the public repository.
- Research paper redistribution must comply with the publishers' licensing and copyright requirements.

## Learning Outcomes

Through this project, the following concepts were implemented:

- Retrieval-Augmented Generation
- Document ingestion and preprocessing
- Text chunking and overlap
- Semantic embeddings
- Vector database integration
- Similarity-based retrieval
- Context-grounded LLM prompting
- Source attribution
- RAG and Non-RAG experimental comparison

## Future Improvements

- Improve retrieval precision and relevance.
- Evaluate different chunk sizes and overlap strategies.
- Compare embedding models.
- Add a Streamlit user interface.
- Improve source citation validation.
- Conduct more extensive hallucination and answer-grounding evaluations.

---

**Internship:** VK Internship – valentiuskryptix  
**Task:** AI-3 – RAG System  
**Points:** 200

*Developed as part of the VK Internship AI-3 RAG System task.*