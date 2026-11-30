from flask import Flask, render_template, request, jsonify
from recipes import RECIPES

app = Flask(__name__)

@app.get("/")
def home():
    return render_template("index.html")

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
    message = str(data.get("message", "")).strip().lower()
    if not message:
        return jsonify({"reply": "Tell me a dish name or the ingredients you have at home."})
    matches = [r for r in RECIPES if message in r["name"].lower() or any(x in message for x in r["ingredients"])]
    if matches:
        names = ", ".join(r["name"] for r in matches[:3])
        return jsonify({"reply": f"You could try {names}. Search the recipe cards below for ingredients and steps."})
    if any(word in message for word in ["chef", "human", "help", "support"]):
        return jsonify({"reply": "For personal cooking guidance, use the Chef Support section. The chef contact shown there is a demo placeholder, not a live connection."})
    return jsonify({"reply": "I’m the HomeChef demo assistant. Tell me what ingredients you have, or search for a dish such as dosa, poha or pulao. This prototype uses a small sample recipe collection; it is not connected to a live AI model yet."})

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
    app.run(host="0.0.0.0", port=5000, debug=True)
