# Lingua — Language Translation Tool

Lingua is a responsive Flask translation workspace built for CodeAlpha Artificial Intelligence Internship Task 1. It translates text using Wikimedia's MinT machine translation service. No API key or Google Cloud billing is required.

## Objectives

- Accept text and source and target languages in a browser.
- Send text through a Flask backend to a real translation service.
- Display results and handle invalid input and service failures clearly.

## Technologies and features

Python, Flask, Requests, python-dotenv, HTML, CSS and JavaScript.

- 30 language choices including English, Hindi, Telugu, Tamil, French, Spanish, German and Japanese.
- Translation, swap, clear, character counter, loading indicator, copy and browser text-to-speech.
- Recent history stored in the browser and a responsive layout.
- Server-side validation and a 5,000-character input limit.

## Project structure

```text
Lingua/
├── app.py
├── requirements.txt
├── .env.example
├── .gitignore
├── README.md
├── run.bat
├── templates/index.html
└── static/
    ├── css/style.css
    └── js/script.js
```

## Run locally

Install Python 3.14 and make sure the Windows Python launcher is available. On Windows, double-click `run.bat`. It creates a virtual environment, installs dependencies and opens the browser after Flask starts. Keep the Command Prompt window open.

Alternatively, run these commands in the project folder on Windows

```powershell
py -3.14 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe app.py
```

Open http://127.0.0.1:5000. Press Ctrl+C to stop the server.

On macOS or Linux, create the environment with `python3 -m venv .venv`, install with `.venv/bin/python -m pip install -r requirements.txt`, and start with `.venv/bin/python app.py`.

## Translation service and privacy

The backend sends entered text and language codes to the [Wikimedia MinT test service](https://translate.wmcloud.org/). It uses open machine translation models. No credentials are needed. The public test instance is suitable for small demonstrations and has no uptime guarantee. Availability and translation quality can vary by language pair. Avoid entering private or sensitive text. The request disables MinT's optional cache flag, but external service processing is subject to Wikimedia's policies.

See [MinT documentation](https://www.mediawiki.org/wiki/Content_translation/Machine_Translation/MinT) and the [API specification](https://translate.wmcloud.org/docs).

## Test

Enter a short phrase, select two languages and click Translate. Try English to Hindi, Telugu or Tamil. Check Swap, Clear, Copy, Listen and recent history. Browser speech and clipboard availability depend on browser support.

The backend accepts JSON at `POST /api/translate` with `text`, `source` and `target` fields. Invalid inputs return HTTP 400. Service failures return 502, 504 or 429.

## Deploy

On Render, connect the repository as a Python web service. Use `pip install -r requirements.txt` as the build command and `gunicorn --bind 0.0.0.0:$PORT app:app` as the start command. No translation key is required. Keep Flask debug mode off. A free host may sleep when inactive and external service availability is outside this project's control.

Optional local settings can be copied from `.env.example` to `.env`. Never commit `.env`.

## Screenshots

Capture the running homepage and a successful translation to add to your internship submission.

## Future enhancements

- Automated browser tests and more accessibility checks.
- A self-hosted translation model for deployments with sufficient resources.
- Language detection and improved support for provider outages.
