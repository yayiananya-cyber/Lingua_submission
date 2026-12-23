from __future__ import annotations

import os

import requests
from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request

load_dotenv()
app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 100 * 1024

# Wikimedia's public MinT test instance provides machine translation without a key.
# It is intended for experimentation and has no guaranteed uptime.
MINT_URL = "https://translate.wmcloud.org/api/translate"
SUPPORTED_LANGUAGES = {
    "ar": "Arabic", "bn": "Bengali", "zh": "Chinese (Simplified)",
    "nl": "Dutch", "en": "English", "fr": "French", "de": "German",
    "el": "Greek", "gu": "Gujarati", "hi": "Hindi", "id": "Indonesian",
    "it": "Italian", "ja": "Japanese", "kn": "Kannada", "ko": "Korean",
    "ml": "Malayalam", "mr": "Marathi", "ne": "Nepali", "pt": "Portuguese",
    "pa": "Punjabi", "ru": "Russian", "es": "Spanish", "sw": "Swahili",
    "ta": "Tamil", "te": "Telugu", "th": "Thai", "tr": "Turkish",
    "uk": "Ukrainian", "ur": "Urdu", "vi": "Vietnamese",
}


@app.get("/")
def home():
    return render_template("index.html", languages=SUPPORTED_LANGUAGES, provider="Wikimedia MinT")


@app.post("/api/translate")
def translate():
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return jsonify(error="Send a JSON object containing text and languages."), 400
    text = payload.get("text")
    source = payload.get("source")
    target = payload.get("target")

    if not isinstance(text, str) or not text.strip():
        return jsonify(error="Enter some text to translate."), 400
    if len(text) > 5000:
        return jsonify(error="Text must be 5,000 characters or fewer."), 400
    if not isinstance(source, str) or not isinstance(target, str):
        return jsonify(error="Choose a supported source and target language."), 400
    if source not in SUPPORTED_LANGUAGES or target not in SUPPORTED_LANGUAGES:
        return jsonify(error="Choose a supported source and target language."), 400
    if source == target:
        return jsonify(error="Choose two different languages."), 400

    # Send plain text to the external service. Disable its optional translation cache.
    try:
        response = requests.post(
            MINT_URL,
            json={
                "content": text.strip(),
                "source_language": source,
                "target_language": target,
                "format": "text",
                "stash": False,
            },
            headers={"User-Agent": "LinguaCodeAlpha/1.0 (https://github.com/yayiananya-cyber/Lingua_submission)"},
            timeout=(8, 45),
        )
        if response.status_code == 429:
            return jsonify(error="Wikimedia MinT is busy. Please try again later."), 429
        if response.status_code == 422:
            return jsonify(error="MinT could not translate this language pair or text."), 400
        response.raise_for_status()
        data = response.json()
        translated = data.get("translation") if isinstance(data, dict) else None
        if not isinstance(translated, str) or not translated.strip():
            raise ValueError("Empty translation")
    except requests.Timeout:
        return jsonify(error="Wikimedia MinT took too long. Please try again."), 504
    except requests.RequestException:
        return jsonify(error="Could not reach Wikimedia MinT. Please try again later."), 502
    except ValueError:
        return jsonify(error="Wikimedia MinT returned an invalid translation."), 502

    return jsonify(translated_text=translated, source=source, target=target)


@app.errorhandler(413)
def too_large(_error):
    return jsonify(error="Request is too large. Keep text under 5,000 characters."), 413


if __name__ == "__main__":
    app.run(debug=os.getenv("FLASK_DEBUG", "false").lower() == "true")
