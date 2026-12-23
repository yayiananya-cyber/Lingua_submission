from __future__ import annotations

import os
import re
from typing import Any

import requests
from flask import Flask, jsonify, render_template, request
from dotenv import load_dotenv

load_dotenv()
app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 100 * 1024  # Keep requests small and predictable.

# MyMemory provides a usable free tier without a cloud key. The optional
# contact email identifies higher-volume requests; keep it in .env, never JS.
TRANSLATE_URL = "https://api.mymemory.translated.net/get"
GOOGLE_TRANSLATE_URL = "https://translation.googleapis.com/language/translate/v2"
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
    provider = "Google Cloud" if os.getenv("GOOGLE_CLOUD_TRANSLATION_API_KEY", "").strip() else "MyMemory"
    return render_template("index.html", languages=SUPPORTED_LANGUAGES, provider=provider)


@app.post("/api/translate")
def translate():
    payload: dict[str, Any] = request.get_json(silent=True) or {}
    text = payload.get("text")
    source = payload.get("source")
    target = payload.get("target")

    if not isinstance(text, str) or not text.strip():
        return jsonify(error="Enter some text to translate."), 400
    if len(text) > 5000:
        return jsonify(error="Text must be 5,000 characters or fewer."), 400
    if source not in SUPPORTED_LANGUAGES or target not in SUPPORTED_LANGUAGES:
        return jsonify(error="Choose a supported source and target language."), 400
    if source == target:
        return jsonify(error="Choose two different languages."), 400

    google_key = os.getenv("GOOGLE_CLOUD_TRANSLATION_API_KEY", "").strip()
    if google_key:
        return translate_with_google(text.strip(), source, target, google_key)

    params = {"q": text.strip(), "langpair": f"{source}|{target}"}
    contact = os.getenv("MYMEMORY_CONTACT_EMAIL", "").strip()
    if contact:
        params["de"] = contact
    try:
        response = requests.get(TRANSLATE_URL, params=params, timeout=(5, 20))
        response.raise_for_status()
        data = response.json()
    except requests.Timeout:
        return jsonify(error="The translation service took too long. Please try again."), 504
    except requests.HTTPError as error:
        if error.response is not None and error.response.status_code == 429:
            return jsonify(error="MyMemory has reached its request limit. Please try again later."), 429
        return jsonify(error="The translation provider could not complete this request."), 502
    except requests.RequestException:
        return jsonify(error="Could not reach the translation service. Check your connection and try again."), 502
    except ValueError:
        return jsonify(error="The translation service returned an invalid response."), 502

    if data.get("responseStatus") != 200:
        if str(data.get("responseStatus")) == "429":
            return jsonify(error="MyMemory has reached its request limit. Please try again later."), 429
        message = data.get("responseDetails") or "The translation service could not complete this request."
        return jsonify(error=message), 502
    translated = data.get("responseData", {}).get("translatedText")
    if not isinstance(translated, str) or not translated:
        return jsonify(error="The translation service returned no translated text."), 502
    # The API returns HTML entities for some punctuation; decode through HTML parser.
    from html import unescape
    return jsonify(translated_text=unescape(translated), source=source, target=target)


def translate_with_google(text: str, source: str, target: str, api_key: str):
    # Keep the API key on the server and out of URLs and browser responses.
    try:
        response = requests.post(
            GOOGLE_TRANSLATE_URL,
            headers={"X-Goog-Api-Key": api_key},
            json={"q": text, "source": source, "target": target, "format": "text"},
            timeout=(5, 20),
        )
        if response.status_code == 429:
            return jsonify(error="Google Cloud Translation has reached its request limit."), 429
        response.raise_for_status()
        translated = response.json()["data"]["translations"][0]["translatedText"]
        if not isinstance(translated, str) or not translated:
            raise ValueError("Empty translation")
    except requests.Timeout:
        return jsonify(error="Google Cloud Translation took too long. Please try again."), 504
    except (requests.RequestException, ValueError, KeyError, IndexError, TypeError):
        return jsonify(error="Google Cloud Translation could not complete the request. Check the server configuration."), 502
    from html import unescape
    return jsonify(translated_text=unescape(translated), source=source, target=target)


@app.errorhandler(413)
def too_large(_error):
    return jsonify(error="Request is too large. Keep text under 5,000 characters."), 413


if __name__ == "__main__":
    app.run(debug=os.getenv("FLASK_DEBUG", "false").lower() == "true")

