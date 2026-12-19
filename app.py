import os
import secrets
from flask import Flask, jsonify, render_template, request, session
from recipes import RECIPES
from ai_service import answer_question, integration_status, AssistantConfigurationError

app = Flask(__name__)
app.config.update(
    SECRET_KEY=os.getenv("FLASK_SECRET_KEY") or secrets.token_urlsafe(48),
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=os.getenv("RENDER", "") == "true",
    MAX_CONTENT_LENGTH=1 * 1024 * 1024,
)

@app.get("/")
def home():
    return render_template("index.html")

@app.get("/health")
def health():
    return jsonify({"status": "ok", "service": "ai-homechef-india"})

@app.get("/api/status")
def status():
    return jsonify(integration_status())

@app.get("/api/recipes")
def recipes():
    query = request.args.get("q", "").strip().lower()
    diet = request.args.get("diet", "all").lower()
    results = []
    for recipe in RECIPES:
        searchable = " ".join([
            recipe["name"], recipe["region"], recipe["category"],
            " ".join(recipe["ingredients"]), recipe["description"]
        ]).lower()
        if query and query not in searchable:
            continue
        if diet != "all" and recipe["diet"].lower() != diet:
            continue
        results.append(recipe)
    return jsonify(results)

@app.post("/api/assistant")
def assistant():
    data = request.get_json(silent=True) or {}
    message = str(data.get("message", "")).strip()
    remember = data.get("remember") is True
    if not message:
        return jsonify({"reply": "Tell me what ingredients you have or what you want to cook."}), 400
    # A random signed session identifier scopes Hindsight memory to this browser.
    if "homechef_profile" not in session:
        session["homechef_profile"] = secrets.token_urlsafe(24)
    try:
        result = answer_question(
            message,
            user_id=session["homechef_profile"],
            remember=remember,
        )
        return jsonify({
            "reply": result["answer"],
            "memory_saved": result["memory_saved"],
            "memories_used": result["memories_used"],
        })
    except AssistantConfigurationError as exc:
        return jsonify({"reply": str(exc), "error": "configuration"}), 503
    except Exception:
        app.logger.exception("AI assistant request failed")
        return jsonify({"reply": "The cooking assistant is temporarily unavailable. Please try again shortly.", "error": "assistant_unavailable"}), 502

@app.get("/api/chefs")
def chefs():
    return jsonify([{
        "name": "Chef Support (Demo)",
        "speciality": "Indian home cooking",
        "status": "Demo profile — not a verified or available chef"
    }])

@app.post("/api/support")
def support():
    data = request.get_json(silent=True) or {}
    question = str(data.get("question", "")).strip()
    if not question:
        return jsonify({"message": "Please enter your cooking question."}), 400
    return jsonify({"message": "Your question has been captured in this demo. Live messaging with a verified chef is not connected yet."})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")))
