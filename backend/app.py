"""
AI Query Assistant - Backend
A Flask REST API that accepts natural language queries and returns
AI-generated responses using the Google Gemini API. Maintains per-session
chat history and is safe to deploy behind a separate frontend origin
thanks to explicit CORS configuration.
"""

import os
import uuid
from datetime import datetime

from flask import Flask, request, jsonify, session
from flask_cors import CORS
from openai import OpenAI
from openai import OpenAIError
from dotenv import load_dotenv

# ---------------------------------------------------------------------------
# Setup
# ---------------------------------------------------------------------------

load_dotenv()  # loads variables from a local .env file when running locally

app = Flask(__name__)

# Flask needs a secret key to sign session cookies (used for chat history)
app.secret_key = os.environ.get("FLASK_SECRET_KEY", "dev-secret-change-me")

# --- CORS ---
# In production, replace "*" with your actual deployed frontend URL,
# e.g. "https://your-username.github.io"
FRONTEND_ORIGIN = os.environ.get("FRONTEND_ORIGIN", "*")
CORS(app, resources={r"/api/*": {"origins": FRONTEND_ORIGIN}}, supports_credentials=True)

# --- AI client (Google Gemini API — OpenAI SDK compatible) ---
# Gemini exposes an OpenAI-compatible endpoint, so we reuse the official
# `openai` Python package and just point it at Google's base_url with a
# Gemini key. Get a free key (no credit card) at https://aistudio.google.com
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")
GEMINI_MODEL = os.environ.get("GEMINI_MODEL", "gemini-2.5-flash")

if not GEMINI_API_KEY:
    # We don't crash on import so the health check still works without a key,
    # but every /api/query call will fail fast with a clear error.
    print("WARNING: GEMINI_API_KEY is not set. Set it in your .env file.")

client = (
    OpenAI(
        api_key=GEMINI_API_KEY,
        base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
    )
    if GEMINI_API_KEY
    else None
)

# In-memory store for chat history, keyed by session id.
# NOTE: this resets whenever the server restarts, and does not scale across
# multiple server instances. For a resume project this is fine; for real
# production use, swap this for Redis or a database.
CHAT_HISTORY = {}

MAX_HISTORY_MESSAGES = 20  # keep the last N messages per session


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def get_session_id():
    """Ensure every browser session has a stable id we can key history on."""
    if "session_id" not in session:
        session["session_id"] = str(uuid.uuid4())
    return session["session_id"]


def build_error(message, status_code):
    response = jsonify({"error": message})
    response.status_code = status_code
    return response


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@app.route("/api/health", methods=["GET"])
def health_check():
    """Simple endpoint to verify the server is up (useful for uptime checks)."""
    return jsonify({"status": "ok", "time": datetime.utcnow().isoformat()})


@app.route("/api/query", methods=["POST"])
def query():
    """
    Accepts: { "query": "your question here" }
    Returns: { "response": "...", "session_id": "...", "history_length": N }
    """
    if client is None:
        return build_error(
            "Server is missing GEMINI_API_KEY. Set it in your environment.", 500
        )

    data = request.get_json(silent=True)
    if not data or "query" not in data or not str(data["query"]).strip():
        return build_error("Request must include a non-empty 'query' field.", 400)

    user_query = str(data["query"]).strip()
    session_id = get_session_id()
    history = CHAT_HISTORY.setdefault(session_id, [])

    # Build the message list sent to Gemini: a system prompt + prior turns + new query
    messages = [
        {"role": "system", "content": "You are a helpful, concise AI assistant."}
    ]
    messages.extend(history)
    messages.append({"role": "user", "content": user_query})

    try:
        completion = client.chat.completions.create(
            model=GEMINI_MODEL,
            messages=messages,
            temperature=0.7,
            max_tokens=5000,
        )
        ai_response = completion.choices[0].message.content

    except OpenAIError as e:
        # Also covers errors from OpenAI-compatible endpoints like Gemini's
        return build_error(f"Gemini API error: {str(e)}", 502)
    except Exception as e:
        return build_error(f"Unexpected server error: {str(e)}", 500)

    # Update session history (trim to keep it bounded)
    history.append({"role": "user", "content": user_query})
    history.append({"role": "assistant", "content": ai_response})
    CHAT_HISTORY[session_id] = history[-MAX_HISTORY_MESSAGES:]

    return jsonify(
        {
            "response": ai_response,
            "session_id": session_id,
            "history_length": len(CHAT_HISTORY[session_id]),
        }
    )


@app.route("/api/history", methods=["GET"])
def get_history():
    """Returns the chat history for the current session."""
    session_id = get_session_id()
    return jsonify({"history": CHAT_HISTORY.get(session_id, [])})


@app.route("/api/history", methods=["DELETE"])
def clear_history():
    """Clears chat history for the current session."""
    session_id = get_session_id()
    CHAT_HISTORY[session_id] = []
    return jsonify({"message": "History cleared."})


# ---------------------------------------------------------------------------
# Error handlers (so the API always returns JSON, never an HTML error page)
# ---------------------------------------------------------------------------

@app.errorhandler(404)
def not_found(e):
    return build_error("Endpoint not found.", 404)


@app.errorhandler(405)
def method_not_allowed(e):
    return build_error("Method not allowed on this endpoint.", 405)


@app.errorhandler(500)
def internal_error(e):
    return build_error("Internal server error.", 500)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    debug = os.environ.get("FLASK_DEBUG", "true").lower() == "true"
    app.run(host="0.0.0.0", port=port, debug=debug)