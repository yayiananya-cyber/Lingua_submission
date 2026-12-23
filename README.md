# Lingua — Language Translation Tool

A small, responsive Flask web app for translating text through Google Cloud Translation or MyMemory. It was built as a CodeAlpha Artificial Intelligence Internship Task 1 project. Translation requests are sent from the Flask server, so API keys and optional contact information stay out of browser code.

## Objectives

- Accept text and source/target language selections in a browser.
- Request a real translation from an external translation service.
- Return clear JSON responses and useful errors from a Python backend.
- Demonstrate a polished responsive interface and beginner-readable structure.

## Technologies

Python, Flask, Requests, python-dotenv, HTML, CSS, JavaScript, and the Google Cloud Translation and MyMemory APIs.

## Features

- 30 language choices, including English, Hindi, Telugu, Tamil, French, Spanish, German, Japanese and more.
- Translation through the server-side `/api/translate` endpoint.
- Input validation, 5,000 character limit, network timeouts, and provider/API error handling.
- Copy, browser text-to-speech, source/target swap, clear, character counter, loading state, and recent history stored locally in the browser.
- Responsive layout for phones and desktops.

## Project structure

```text
LanguageTranslationTool/
├── app.py
├── requirements.txt
├── .env.example
├── .gitignore
├── README.md
├── run.bat
├── templates/
│   └── index.html
└── static/
    ├── css/style.css
    └── js/script.js
```

## Requirements

Install Python 3.14 (the project has been configured and verified with Python 3.14.6). A network connection is required to install packages and request translations. MyMemory offers a public free endpoint without a key, subject to its current usage policy, quotas, availability, and supported language pairs. This app reports provider errors instead of substituting sample translations.

## Install and run locally

On Windows, double-click `run.bat`. On first launch it finds Python 3.14 (`py -3.14`, or `python` as a fallback), creates a local `.venv`, installs `requirements.txt`, starts Flask, waits for the homepage to respond, and opens <http://127.0.0.1:5000> in your default browser. Keep the Command Prompt window open while using Lingua. The first launch needs internet access to install packages; later launches check the installed dependencies. If setup or startup fails, read the clear error message and traceback in that window.

Alternatively, open a terminal in this project folder and run:

```powershell
python --version
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe app.py
```

Confirm the first command reports Python 3.14.x. If the Python launcher is installed and working, use `py -3.14` in the virtual environment command. `run.bat` uses the same Python 3.14 selection, creates `.venv`, and opens the browser automatically after the server responds. Press Ctrl+C in the Command Prompt window to stop Flask.

## Translation API configuration

For Google Cloud Translation, create a Google Cloud project, enable billing and the Cloud Translation API, and create an API key restricted to that API. Set the key in your local `.env` file or in the hosting service's environment settings.

```dotenv
GOOGLE_CLOUD_TRANSLATION_API_KEY=your_key_here
FLASK_DEBUG=false
```

Google Cloud charges for usage according to its pricing. Keep the key out of GitHub and browser code. See the [Google Cloud setup guide](https://cloud.google.com/translate/docs/setup) and [pricing](https://cloud.google.com/products/translate/pricing).

When no Google key is configured, Lingua uses MyMemory's public endpoint. An optional contact email can identify requests to MyMemory and may increase the quota.

```dotenv
MYMEMORY_CONTACT_EMAIL=you@example.com
FLASK_DEBUG=false
```

MyMemory may rate-limit requests from shared hosting addresses. When this happens, configure Google Cloud Translation as described above or wait for the provider's limit to reset. Never commit `.env`.

## API behavior

Send JSON to `POST /api/translate`:

```json
{"text":"Good morning","source":"en","target":"hi"}
```

Success returns `translated_text`, `source`, and `target`. Invalid input returns HTTP 400. Rate limits return 429, and other provider or network failures return 502 or 504.

## Manual checks

With the server running, try a short English-to-Hindi or English-to-Spanish phrase, then switch the pair and translate again. Check blank input, identical languages, and a long input. Exercise Copy, Listen, Swap, Clear, and recent-history selection. The translation endpoint needs internet access; browser speech and clipboard availability depend on browser support and permissions. On a development machine, backend validation can also be checked with:

```powershell
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:5000/api/translate -ContentType 'application/json' -Body '{"text":"Good morning","source":"en","target":"hi"}'
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:5000/api/translate -ContentType 'application/json' -Body '{"text":" ","source":"en","target":"hi"}'
```

The second command should produce an HTTP 400 error. A live translation can only be verified when the provider and network are available.

## Deployment

Use a Python-capable host such as Render, Railway, or a small VPS. Push this folder to GitHub, configure the build command `pip install -r requirements.txt`, and start command `gunicorn --bind 0.0.0.0:$PORT app:app`. Set `GOOGLE_CLOUD_TRANSLATION_API_KEY` in the host's environment settings to use Google Cloud. Keep `FLASK_DEBUG=false` and never commit `.env`. Check the provider's current terms, quotas, and privacy requirements before making the app public.

## Screenshots

Add a screenshot of the homepage here after running the application, for example `![Lingua homepage](docs/screenshot.png)`. No screenshot is included yet.

## Future enhancements

- Add a configurable paid translation provider with server-side credentials.
- Add language auto-detection, rate limiting, and provider quota monitoring.
- Add account-based synchronized history and automated backend tests.
- Add accessibility and browser coverage checks across more devices.











