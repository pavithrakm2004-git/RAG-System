
"use client";

import { useState } from "react";

type Source = {
  source: string;
};

export default function Home() {
  const [question, setQuestion] = useState("");
  const [answer, setAnswer] = useState("");
  const [sources, setSources] = useState<Source[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function askQuestion(e: React.FormEvent) {
    e.preventDefault();

    if (!question.trim()) return;

    setLoading(true);
    setError("");
    setAnswer("");
    setSources([]);

    try {
      const response = await fetch(
        process.env.NEXT_PUBLIC_API_URL + "/ask",
        {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ question }),
        }
      );

      const data = await response.json();

      if (!response.ok || data.error) {
        throw new Error(data.error || "Something went wrong.");
      }

      setAnswer(data.answer);
      setSources(data.sources || []);
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Unable to connect to the server."
      );
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="min-h-screen bg-[#f5f7fb] px-5 py-10 text-gray-800">
      <div className="mx-auto max-w-3xl">
        <header className="mb-10 text-center">
          <div className="mb-3 text-4xl">📚</div>
          <h1 className="text-3xl font-bold text-blue-900">
            RAG Research Assistant
          </h1>
          <p className="mt-3 text-gray-600">
            Ask questions and get answers grounded in research papers.
          </p>
          <span className="mt-4 inline-block rounded-full bg-green-100 px-4 py-1 text-sm text-green-700">
            ● AI Research Assistant Ready
          </span>
        </header>

        <section className="rounded-2xl bg-white p-6 shadow-sm">
          <h2 className="mb-2 text-xl font-semibold">
            Ask your research question
          </h2>
          <p className="mb-5 text-sm text-gray-500">
            Your questions are answered using the indexed research documents.
          </p>

          <form onSubmit={askQuestion}>
            <textarea
              value={question}
              onChange={(e) => setQuestion(e.target.value)}
              placeholder="Example: What are the main findings of the research papers?"
              rows={4}
              className="w-full rounded-xl border border-gray-300 p-4 outline-none focus:border-blue-500"
            />

            <button
              type="submit"
              disabled={loading || !question.trim()}
              className="mt-4 w-full rounded-xl bg-blue-700 px-5 py-3 font-semibold text-white hover:bg-blue-800 disabled:cursor-not-allowed disabled:opacity-50"
            >
              {loading ? "Searching research papers..." : "Ask Question"}
            </button>
          </form>
        </section>

        {loading && (
          <p className="mt-6 text-center text-blue-700">
            Searching documents and generating your answer...
          </p>
        )}

        {error && (
          <div className="mt-6 rounded-xl border border-red-200 bg-red-50 p-4 text-red-700">
            {error}
          </div>
        )}

        {answer && (
          <section className="mt-6 rounded-2xl bg-white p-6 shadow-sm">
            <h2 className="mb-4 text-xl font-semibold text-blue-900">
              Answer
            </h2>
            <p className="whitespace-pre-wrap leading-7">{answer}</p>

            <div className="mt-6 border-t pt-5">
              <h3 className="mb-3 font-semibold">📄 Retrieved Sources</h3>
              {sources.length > 0 ? (
                <ul className="list-inside list-disc space-y-2 text-sm text-gray-600">
                  {sources.map((source, index) => (
                    <li key={index}>
                      {source.source || JSON.stringify(source)}
                    </li>
                  ))}
                </ul>
              ) : (
                <p className="text-sm text-gray-500">
                  No source information returned.
                </p>
              )}
            </div>
          </section>
        )}

        <footer className="mt-10 text-center text-sm text-gray-500">
          Powered by Gemini AI · Pinecone · Retrieval-Augmented Generation
        </footer>
      </div>
    </main>
  );
}
