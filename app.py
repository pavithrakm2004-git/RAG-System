
from fastapi import FastAPI
from pydantic import BaseModel
from rag_chat import answer_question
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="RAG Research Assistant")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "https://rag-research-assistant-pcdzul1hn-pavithrakm657-4505.vercel.app",
        "https://rag-research-assistant-self.vercel.app",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class QuestionRequest(BaseModel):
    question: str


@app.get("/")
def home():
    return {"message": "RAG Research Assistant API is running!"}


@app.post("/ask")
def ask_question(request: QuestionRequest):
    question = request.question.strip()

    if not question:
        return {"error": "Please enter a question."}

    answer, sources = answer_question(question)

    return {
        "answer": answer,
        "sources": sources
    }
