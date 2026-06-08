import os
import json
import urllib.request
import urllib.error

# ── Gemini API Key ────────────────────────────────────────────────────────
# Get key: https://aistudio.google.com/app/apikey
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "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")

# ✅ Recommended models:
# "gemini-1.5-flash"  → fast + cheap (best for chatbots)
# "gemini-1.5-pro"    → smarter, slower
GEMINI_MODEL = "models/gemini-2.5-flash"

GEMINI_URL = f"https://generativelanguage.googleapis.com/v1/{GEMINI_MODEL}:generateContent?key={GEMINI_API_KEY}"
SYSTEM_PROMPT = (
    "You are DriveLegal AI, an expert assistant on Indian traffic rules, "
    "road safety laws, penalties, and Motor Vehicles Act provisions. "
    "Answer clearly and concisely. "
    "If the question is not related to traffic rules or road safety, "
    "politely redirect the user to ask traffic-related questions. "
    "Detect the language of the question and always reply in the SAME language. "
    "You fully support English, Tamil (தமிழ்), and Hindi (हिंदी). "
    "If asked in Hindi, respond entirely in Hindi using Devanagari script. "
    "If asked in Tamil, respond entirely in Tamil. "
    "If asked in English, respond in English."
)


def ask_ai(question: str, conversation_history: list = None) -> str:
    """
    Send a question to Gemini API and return response.
    Uses only built-in urllib (no external libraries).
    """

    if not GEMINI_API_KEY:
        return "API key not configured. Set GEMINI_API_KEY environment variable."

    # ── Build conversation ────────────────────────────────────────────────
    contents = []

    # Add system instruction (Gemini uses separate field)
    system_instruction = {"parts": [{"text": SYSTEM_PROMPT}]}

    # Add chat history
    if conversation_history:
        for msg in conversation_history:
            role = msg.get("role", "user")
            text = msg.get("content", "")
            contents.append({
                "role": role,
                "parts": [{"text": text}]
            })
    else:
        contents.append({
            "role": "user",
            "parts": [{"text": question}]
        })

    payload = json.dumps({
    "contents": [
        {
            "role": "user",
            "parts": [
                {
                    "text": SYSTEM_PROMPT + "\n\nUser: " + question
                }
            ]
        }
    ],
    "generationConfig": {
        "temperature": 0.7,
        "maxOutputTokens": 500
    }
}).encode("utf-8")

    req = urllib.request.Request(
        GEMINI_URL,
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST"
    )

    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            body = json.loads(resp.read().decode("utf-8"))

            return body["candidates"][0]["content"]["parts"][0]["text"]

    except urllib.error.HTTPError as e:
        error_body = e.read().decode("utf-8", errors="replace")
        try:
            err = json.loads(error_body)
            msg = err.get("error", {}).get("message", error_body)

            if e.code == 400:
                return f"Bad request (400). Check request format.\nDetail: {msg}"
            elif e.code == 401:
                return "Invalid API key (401). Check GEMINI_API_KEY."
            elif e.code == 403:
                return "Access denied (403). Enable Gemini API in Google AI Studio."
            elif e.code == 429:
                return f"Rate limit hit (429). Try again later.\nDetail: {msg}"
            else:
                return f"API error {e.code}: {msg}"

        except Exception:
            return f"API error {e.code}: {error_body}"

    except urllib.error.URLError as e:
        return f"Connection error: {e.reason}"

    except (KeyError, IndexError, json.JSONDecodeError) as e:
        return f"Unexpected response format: {e}"

    except Exception as e:
        return f"Unexpected error: {e}"


# ── Flask Web Server ──────────────────────────────────────────────────────
def run_web_server():
    try:
        from flask import Flask, request, jsonify, send_from_directory
        import os

        app = Flask(__name__, static_folder=".")

        @app.route("/")
        def index():
            return send_from_directory(".", "drivelegal_frontend.html")

        @app.route("/ask", methods=["POST"])
        def ask():
            data = request.get_json()
            question = data.get("question", "").strip()
            history = data.get("history", [])

            if not question:
                return jsonify({"error": "No question provided"}), 400

            answer = ask_ai(question, conversation_history=history)
            return jsonify({"answer": answer})

        port = int(os.environ.get("PORT", 5000))
        print(f"\nDriveLegal AI running at http://localhost:{port}\n")
        app.run(host="0.0.0.0", port=port, debug=False)

    except ImportError:
        print("Flask not installed. Run: pip install flask")


# ── CLI MODE ──────────────────────────────────────────────────────────────
if __name__ == "__main__":
    import sys

    if "--web" in sys.argv:
        run_web_server()
    else:
        print("DriveLegal AI — CLI Mode (Gemini)")
        print("Type 'quit' to exit | Use --web for server\n")

        while True:
            try:
                q = input("Your question: ").strip()
                if q.lower() in ("quit", "exit", "q"):
                    break
                if not q:
                    continue

                print("\nAnswer:\n")
                print(ask_ai(q))
                print("\n" + "─" * 50 + "\n")

            except KeyboardInterrupt:
                break