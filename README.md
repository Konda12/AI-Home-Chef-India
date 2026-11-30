# AI HomeChef India

AI HomeChef India is an early web prototype for discovering Indian recipes and getting basic cooking guidance. Users can search by dish, region or ingredients, view step-by-step methods, and try a simple text assistant.

## Features
- Search the starter recipe collection by dish, region or ingredient.
- Filter recipes by vegetarian or vegan preference.
- View recipe descriptions, ingredients and cooking steps.
- Try a basic ingredient-based assistant.
- Submit a cooking question to preview the chef-support flow.

## Run locally

Python 3.10 or newer is recommended.

```bash
python -m venv .venv
```

Activate the environment:

**Windows**
```powershell
.venv\Scripts\activate
```

**macOS / Linux**
```bash
source .venv/bin/activate
```

Install dependencies and start the app:

```bash
pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:5000 in your browser.

## Run with Docker

Build the image:

```bash
docker build -t ai-homechef-india .
```

Start the app:

```bash
docker run --rm -p 5000:5000 ai-homechef-india
```

Then open http://localhost:5000.

## Current prototype limitations

This is a demonstration, not a production AI service. Recipe search and assistant responses use a small local sample dataset and simple text matching; Gemini or another live language model is not connected. The chef-support form demonstrates the intended flow only: it does not connect to a real chef, and no chef credentials are verified. User questions are not stored or routed to a support team.

Before a public launch, add expert-reviewed recipes and quantities, secure accounts, a database, verified chef onboarding, real-time messaging, privacy controls, allergy and dietary safeguards, and appropriate testing.
