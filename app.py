"""Flask + Waitress entry point for the Game Requirements RAG chatbot."""
import os

from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request

load_dotenv()

from crew.crew import answer_with_crew
from rag.ingest import get_vectorstore

app = Flask(__name__)

_vectorstore = None


def get_vs():
    """Lazily build/load the vector store so startup stays fast."""
    global _vectorstore
    if _vectorstore is None:
        _vectorstore = get_vectorstore()
    return _vectorstore


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/health")
def health():
    return jsonify(status="ok", service="game-requirements-rag")


@app.route("/ask", methods=["POST"])
def ask():
    payload = request.get_json(silent=True) or {}
    question = (payload.get("question") or "").strip()
    if not question:
        return jsonify(error="'question' is required"), 400
    try:
        get_vs()  # ensure documents are indexed before asking
        answer = answer_with_crew(question)
        return jsonify(question=question, answer=answer)
    except Exception as exc:  # pragma: no cover
        app.logger.exception("Failed to answer question")
        return jsonify(error=str(exc)), 500


if __name__ == "__main__":
    from waitress import serve

    port = int(os.getenv("PORT", "8000"))
    print(f"* Serving with Waitress on http://0.0.0.0:{port}")
    serve(app, host="0.0.0.0", port=port, threads=8)
