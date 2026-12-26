import os

import streamlit as st
from dotenv import load_dotenv
from google.genai import errors
from httpx import HTTPError

from assistant_core import DEFAULT_MODEL, answer

load_dotenv()
st.set_page_config(page_title="Security Q&A", layout="centered")
key = (os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY") or "").strip()
model = os.getenv("GEMINI_MODEL", "").strip() or DEFAULT_MODEL
mode = model if key else "Offline FAQ"
if st.session_state.get("mode") != mode:
    st.session_state.mode = mode
    st.session_state.messages = []

st.title("Security Q&A")
st.sidebar.subheader("Session")
st.sidebar.write(mode)
if st.sidebar.button("Clear chat history"):
    st.session_state.messages = []

if key:
    st.caption("Gemini receives your question and up to six previous exchanges. "
               "Keep secrets and personal information out of the chat. Verify advice.")
else:
    st.info("Offline FAQ · No AI requests. Ask about phishing, passwords, prompt injection or API keys.")

history = st.session_state.messages
for message in history:
    st.chat_message(message["role"]).text(message["text"])

question = st.chat_input("Ask a security question", max_chars=3000)
if question and question.strip():
    question = question.strip()
    st.chat_message("user").text(question)
    with st.chat_message("assistant"):
        try:
            with st.spinner("Preparing a response…"):
                response = answer(question, history, key, model)
        except errors.APIError as exc:
            if exc.code == 429:
                st.error("Gemini quota or rate limit reached. Try again later.")
            else:
                st.error("Gemini rejected the request. Check model availability and API access.")
        except (HTTPError, TimeoutError, ValueError, OSError):
            st.error("No response received. Check your connection or try rephrasing.")
        else:
            st.text(response)
            history.extend([{"role": "user", "text": question},
                            {"role": "assistant", "text": response}])
            del history[:-40]
