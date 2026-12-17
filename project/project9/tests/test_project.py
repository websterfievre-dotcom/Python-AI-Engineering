import base64
import io
import json
import tempfile
import unittest
from pathlib import Path

import httpx
from fastapi.testclient import TestClient
from openai import OpenAI
from PIL import Image, PngImagePlugin

from src.config import ensure_env
from src.main import FIXTURES, create_app
from src.triage import (DemoAnalyzer, Kind, MAX_BYTES, Observation, OpenAIAnalyzer,
                        Quality, decide, normalize)


class TriageTests(unittest.TestCase):
    def setUp(self):
        self.web = TestClient(create_app("demo", DemoAnalyzer(FIXTURES)))

    def tearDown(self):
        self.web.close()

    def send_image(self, raw, mime="image/png"):
        return self.web.post("/api/triage", headers={"Content-Type": mime}, content=raw)

    def test_home_and_status(self):
        page = self.web.get("/")
        self.assertEqual(page.status_code, 200)
        self.assertIn("Triagem de documentos", page.text)
        self.assertEqual(page.headers["Cache-Control"], "no-store")
        self.assertEqual(self.web.get("/api/status").json(), {"mode": "demo", "configured": True})

    def test_examples_round_trip(self):
        for example, expected in [
            ("legivel", {"decision": "ready_for_review", "document_type": "identity", "quality": "readable"}),
            ("borrada", {"decision": "retake_photo", "document_type": "unknown", "quality": "blurry"}),
            ("recibo", {"decision": "wrong_document", "document_type": "receipt", "quality": "readable"}),
        ]:
            with self.subTest(example=example):
                image = self.web.get(f"/examples/{example}")
                self.assertEqual(image.status_code, 200)
                result = self.send_image(image.content, image.headers["content-type"])
                self.assertEqual(result.status_code, 200)
                body = result.json()
                self.assertEqual({key: body[key] for key in expected}, expected)
                self.assertEqual(body["mode"], "demo")
        self.assertEqual(self.web.get("/examples/inexistente").status_code, 404)

    def test_unknown_valid_png_is_not_fake_classified(self):
        image = io.BytesIO()
        Image.new("RGB", (30, 30), "red").save(image, format="PNG")
        self.assertEqual(self.send_image(image.getvalue()).status_code, 422)

    def test_invalid_or_corrupted_file(self):
        self.assertEqual(self.send_image(b"corrupt").status_code, 400)
        self.assertEqual(self.send_image(b"not an image", "application/pdf").status_code, 415)
        self.assertEqual(self.send_image(b"").status_code, 400)

    def test_over_size_with_and_without_length(self):
        self.assertEqual(self.send_image(b"x" * (MAX_BYTES + 1)).status_code, 413)
        stream = (b"x" * 1024 * 1024 for _ in range(6))
        reply = self.web.post("/api/triage", headers={"Content-Type": "image/png"}, content=stream)
        self.assertEqual(reply.status_code, 413)

    def test_image_metadata_is_removed(self):
        image = io.BytesIO()
        metadata = PngImagePlugin.PngInfo()
        metadata.add_text("Owner", "not-for-the-provider")
        Image.new("RGB", (100, 100)).save(image, format="PNG", pnginfo=metadata)
        with Image.open(io.BytesIO(normalize(image.getvalue()))) as normalized:
            self.assertNotIn("Owner", normalized.info)

    def test_unreadable_never_ready(self):
        result = decide(Observation(document_type=Kind.IDENTITY, quality=Quality.CROPPED), "openai")
        self.assertEqual(result.decision, "retake_photo")

    def test_missing_key_requires_configuration(self):
        with TestClient(create_app("openai")) as client:
            self.assertFalse(client.get("/api/status").json()["configured"])
            result = client.post("/api/triage", headers={"Content-Type": "image/png"}, content=b"x")
        self.assertEqual(result.status_code, 503)

    def test_env_created_once(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / ".env.example").write_text("OPENAI_API_KEY=\n", encoding="utf-8")
            env = ensure_env(root)
            self.assertEqual(env.read_text(), "OPENAI_API_KEY=\n")
            env.write_text("OPENAI_API_KEY=LOCAL_PLACEHOLDER\n", encoding="utf-8")
            ensure_env(root)
            self.assertEqual(env.read_text(), "OPENAI_API_KEY=LOCAL_PLACEHOLDER\n")

    def test_live_provider_request_with_mocked_http(self):
        seen = []
        def respond(request):
            body = json.loads(request.content)
            seen.append(body)
            self.assertEqual(request.url.path, "/v1/responses")
            self.assertFalse(body["store"])
            self.assertTrue(body["text"]["format"]["strict"])
            data_url = body["input"][1]["content"][1]["image_url"]
            data = base64.b64decode(data_url.split(",")[1])
            self.assertTrue(data.startswith(b"\x89PNG"))
            return httpx.Response(200, json={
                "id": "resp_fixture", "object": "response", "created_at": 1,
                "status": "completed", "model": body["model"],
                "output": [{"id": "msg_fixture", "type": "message", "role": "assistant", "status": "completed",
                            "content": [{"type": "output_text", "text": '{"document_type":"receipt","quality":"readable"}',
                                         "annotations": []}]}],
                "parallel_tool_calls": False, "tool_choice": "auto", "tools": [],
            })
        with httpx.Client(transport=httpx.MockTransport(respond)) as http:
            provider = OpenAI(api_key="local-placeholder", http_client=http, base_url="https://api.openai.com/v1")
            with TestClient(create_app("openai", OpenAIAnalyzer("unused", "gpt-5.4-mini", client=provider))) as client:
                image = (FIXTURES / "recibo.png").read_bytes()
                response = client.post("/api/triage", headers={"Content-Type": "image/png"}, content=image)
        self.assertEqual(len(seen), 1)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["decision"], "wrong_document")


if __name__ == "__main__":
    unittest.main()
