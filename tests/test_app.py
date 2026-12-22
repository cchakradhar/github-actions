import os
import unittest
from unittest.mock import Mock, patch

import httpx
from fastapi.testclient import TestClient

from app.assistant import sanitize
from app.main import app


class AppTests(unittest.TestCase):
    def setUp(self):
        self.env = patch.dict(os.environ, {"AI_MODE": "demo"}, clear=False)
        self.env.start()
        self.addCleanup(self.env.stop)
        self.client = TestClient(app)

    def test_health(self):
        self.assertEqual(self.client.get("/health").json(), {"status": "ok"})

    def test_ui(self):
        self.assertIn("OpsBuddy", self.client.get("/").text)

    def test_image_pull(self):
        response = self.client.post("/api/analyze", json={"log": "ImagePullBackOff"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["mode"], "demo")
        self.assertIn("image", response.json()["analysis"].lower())

    def test_crash_loop(self):
        response = self.client.post("/api/analyze", json={"log": "CrashLoopBackOff"})
        self.assertIn("previous container logs", response.json()["analysis"])

    def test_unknown_error(self):
        response = self.client.post("/api/analyze", json={"log": "Unknown failure"})
        self.assertIn("insufficient evidence", response.json()["analysis"])

    def test_invalid_input(self):
        for log in ("", "    ", "a" * 4001):
            with self.subTest(log_length=len(log)):
                self.assertEqual(self.client.post("/api/analyze", json={"log": log}).status_code, 422)

    def test_redaction(self):
        log = 'password="example value" token=abc Authorization: Bearer abc.def'
        cleaned = sanitize(log)
        self.assertNotIn("example value", cleaned)
        self.assertNotIn("abc", cleaned)
        self.assertIn("[REDACTED]", cleaned)

    @patch("app.assistant.httpx.post")
    def test_gemini_success(self, post):
        post.return_value = Mock()
        post.return_value.json.return_value = {
            "candidates": [{"content": {"parts": [{"text": "Check the image tag."}]}}]
        }
        with patch.dict(os.environ, {"AI_MODE": "gemini", "GEMINI_MODEL": "test-model", "GEMINI_API_KEY": "fake"}):
            response = self.client.post("/api/analyze", json={"log": "ImagePullBackOff token=demo"})
        self.assertEqual(response.json(), {"mode": "gemini", "analysis": "Check the image tag."})
        self.assertNotIn("token=demo", str(post.call_args.kwargs["json"]))

    @patch("app.assistant.httpx.post", side_effect=httpx.ConnectError("upstream unavailable"))
    def test_gemini_failure(self, _post):
        with patch.dict(os.environ, {"AI_MODE": "gemini", "GEMINI_MODEL": "test-model", "GEMINI_API_KEY": "fake"}):
            response = self.client.post("/api/analyze", json={"log": "test failed"})
        self.assertEqual(response.status_code, 503)
        self.assertNotIn("upstream unavailable", response.text)

    def test_gemini_requires_configuration(self):
        with patch.dict(os.environ, {"AI_MODE": "gemini", "GEMINI_MODEL": "", "GEMINI_API_KEY": ""}):
            self.assertEqual(self.client.post("/api/analyze", json={"log": "403"}).status_code, 503)


if __name__ == "__main__":
    unittest.main()
