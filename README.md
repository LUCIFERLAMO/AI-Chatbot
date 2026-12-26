# Security Q&A

A Streamlit app for defensive security questions. It runs immediately with four offline FAQ topics. Set a Gemini key to enable conversational responses through the Google Gen AI SDK.

## Run locally

Use Python 3.12. From the project directory on Linux or macOS run

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest -v
python -m streamlit run app.py --server.address=127.0.0.1
```

On Windows use `.venv\\Scripts\\activate` for activation. Open http://localhost:8501 and try “What is prompt injection?” The offline FAQ also covers phishing, passwords and API keys. Offline answers are fixed text.

## Gemini mode

Copy .env.example to .env and set GEMINI_API_KEY locally. GOOGLE_API_KEY is supported for older installations. Set GEMINI_MODEL to a supported text model available to your account if needed. Restart the app after changes. Keep credentials private and check provider pricing and data policies.

Gemini receives your question and up to six previous exchanges. The app keeps up to 20 completed exchanges in session memory. Clear chat history resets that local history. Never paste personal data or secrets into the chat. AI answers can be wrong. The system prompt provides guidance and cannot enforce security guarantees.

## Docker

```sh
docker build -t security-chat .
docker run --rm -p 127.0.0.1:8501:8501 security-chat
```

For Gemini, add `--env-file .env` before the image name. The image runs as a non-root user. The app has no authentication, so keep it local. On networks with a private certificate authority, supply a trusted PEM bundle at build time with `docker build --secret id=ca,src=/path/to/bundle.pem -t security-chat .`.

Tests run Streamlit's app harness, simulate provider responses and check session clearing, message roles, history limits and failure handling. No Gemini account is required for tests.
