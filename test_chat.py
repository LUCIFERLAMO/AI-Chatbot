import os
import unittest
from unittest.mock import patch

from streamlit.testing.v1 import AppTest

from assistant_core import DEFAULT_MODEL, answer


@patch.dict(os.environ, {"GEMINI_API_KEY": "", "GOOGLE_API_KEY": "",
                         "PYTHON_DOTENV_DISABLED": "1"})
class ChatTests(unittest.TestCase):
    def test_offline_and_clear(self):
        app = AppTest.from_file("app.py", default_timeout=15).run()
        app.chat_input[0].set_value("What is prompt injection?").run()
        self.assertFalse(app.exception)
        self.assertIn("authorization", app.text[-1].value)
        app.button[0].click().run()
        self.assertEqual(len(app.chat_message), 0)

    @patch("assistant_core.genai.Client")
    def test_gemini_history(self, client):
        generate = client.return_value.__enter__.return_value.models.generate_content
        generate.return_value.text = "Example advice"
        history = [{"role": "user", "text": "hello"}, {"role": "assistant", "text": "hi"}] * 8
        self.assertEqual(answer("Next", history, "fake", DEFAULT_MODEL), "Example advice")
        turns = generate.call_args.kwargs["contents"]
        self.assertEqual(len(turns), 13)
        self.assertEqual(turns[-2].role, "model")
        self.assertEqual(turns[-1].parts[0].text, "Next")
        generate.return_value.text = None
        with self.assertRaises(ValueError):
            answer("Next", history, "fake", DEFAULT_MODEL)

    @patch("assistant_core.answer", side_effect=TimeoutError("private details"))
    def test_timeout_does_not_store_or_expose_details(self, mock):
        app = AppTest.from_file("app.py", default_timeout=15).run()
        app.chat_input[0].set_value("hello").run()
        self.assertFalse(app.exception)
        self.assertIn("No response", app.error[0].value)
        self.assertEqual(app.session_state["messages"], [])
