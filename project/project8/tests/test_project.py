import base64
import json
import os
import subprocess
import sys
import tempfile
import unittest
from contextlib import contextmanager
from pathlib import Path
from unittest.mock import patch

import httpx
from langchain_openai import ChatOpenAI
from pydantic import ValidationError

from src.demo import DemoGateway
from src.gateway import OpenAIGateway
from src.image_parser import InputError, load_image
from src.main import ROOT, analyze
from src.models import ContractChangeOutput, ParsedContract
from src.setup_env import ensure_env
from src.tracing import Trace

FIXTURES = ROOT / "data/test_contracts"


class FakeLangfuse:
    def __init__(self):
        self.spans = []
        self.stack = []

    @contextmanager
    def start_as_current_observation(self, **kwargs):
        stack = self.stack
        owner = self
        observation = {**kwargs, "parent": stack[-1] if stack else None}
        class Span:
            def update(self, **changes):
                observation.update(changes)
        owner.spans.append(observation)
        stack.append(observation["name"])
        try:
            yield Span()
        finally:
            stack.pop()


def fixtures(name):
    return tuple(load_image(FIXTURES / f"{name}_{side}.png") for side in ("original", "amendment"))


class ProjectTests(unittest.TestCase):
    def test_env_created_once_and_existing_values_preserved(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / ".env.example").write_bytes(b"OPENAI_API_KEY=\n")
            self.assertTrue(ensure_env(root))
            self.assertEqual((root / ".env").read_bytes(), b"OPENAI_API_KEY=\n")
            (root / ".env").write_bytes(b"OPENAI_API_KEY=local-test-value\n")
            self.assertFalse(ensure_env(root))
            self.assertEqual((root / ".env").read_bytes(), b"OPENAI_API_KEY=local-test-value\n")

    def test_cli_simple(self):
        command = [sys.executable, "-m", "src.main", "--demo", "data/test_contracts/simple_original.png",
                   "data/test_contracts/simple_amendment.png"]
        run = subprocess.run(command, cwd=ROOT, check=True, capture_output=True, encoding="utf-8")
        data = json.loads(run.stdout)
        self.assertEqual(data["sections_changed"], ["2"])
        for value in ("USD 800", "USD 950", "día 10", "día 15"):
            self.assertIn(value, data["summary_of_the_change"])

    def test_complex_demo(self):
        trace = Trace()
        report = analyze(*fixtures("complex"), DemoGateway(trace), trace)
        self.assertEqual(report.sections_changed, ["2", "3", "5"])
        for marker in ("ADICIÓN", "MODIFICACIÓN", "ELIMINACIÓN", "Uruguay", "48 horas"):
            self.assertIn(marker, report.summary_of_the_change)

    def test_wrong_pair_stops(self):
        trace = Trace()
        with self.assertRaisesRegex(InputError, "mesmo contrato"):
            analyze(fixtures("simple")[0], fixtures("complex")[1], DemoGateway(trace), trace)

    def test_strict_schema(self):
        valid = {"sections_changed": ["2"], "topics_touched": ["Monto"], "summary_of_the_change": "Antes 1, ahora 2"}
        for invalid in ({"sections_changed": [2]}, {"sections_changed": ["2", "2 "]},
                        {"topics_touched": []}, {"summary_of_the_change": " "}, {"extra": "no"}):
            with self.subTest(invalid=invalid), self.assertRaises(ValidationError):
                ContractChangeOutput.model_validate({**valid, **invalid})

    def test_corrupt_image(self):
        with tempfile.TemporaryDirectory() as d:
            file = Path(d) / "bad.png"
            file.write_bytes(b"not a PNG")
            with self.assertRaises(InputError):
                load_image(file)

    def test_base64_round_trip(self):
        scan = fixtures("simple")[0]
        self.assertTrue(scan.data_url().startswith("data:image/png;base64,"))
        self.assertEqual(base64.b64decode(scan.data_url().split(",")[1]), scan.data)

    def test_unreadable_stops_before_agents(self):
        fake = FakeLangfuse()
        trace = Trace(fake)
        with patch.object(DemoGateway, "transcribe", return_value=ParsedContract(text="Texto incompleto", unreadable_regions=["cláusula 2"])):
            with self.assertRaisesRegex(InputError, "ilegível"):
                analyze(*fixtures("simple"), DemoGateway(trace), trace)
        self.assertEqual([span["name"] for span in fake.spans], ["contract-analysis"])

    def test_trace_hierarchy_redacted(self):
        fake = FakeLangfuse()
        trace = Trace(fake)
        analyze(*fixtures("simple"), DemoGateway(trace), trace)
        self.assertEqual([x["name"] for x in fake.spans],
                         ["contract-analysis", "parse_original_contract", "parse_amendment_contract",
                          "contextualization_agent", "extraction_agent", "validate_output"])
        self.assertTrue(all(x["parent"] == "contract-analysis" for x in fake.spans[1:]))
        self.assertTrue(all("latency_ms" in x["metadata"] for x in fake.spans))
        self.assertNotIn("USD 950", json.dumps(fake.spans))
        self.assertNotIn("base64,", json.dumps(fake.spans))

    def test_langfuse_sdk_exports_real_spans_locally(self):
        from langfuse import Langfuse
        from opentelemetry.sdk.trace import TracerProvider
        from opentelemetry.sdk.trace.sampling import ALWAYS_ON
        from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter

        exporter = InMemorySpanExporter()
        provider = TracerProvider(sampler=ALWAYS_ON)
        with patch.dict(os.environ, {"LANGFUSE_TRACING_ENABLED": "true", "LANGFUSE_SAMPLE_RATE": "1", "ALL_PROXY": "", "all_proxy": "", "HTTPS_PROXY": "", "https_proxy": "", "HTTP_PROXY": "", "http_proxy": ""}), patch("langfuse._client.span_processor.OTLPSpanExporter", return_value=exporter):
            client = Langfuse(public_key="pk-lf-local-fixture", secret_key="sk-lf-local-fixture",
                              host="https://langfuse.invalid", tracer_provider=provider,
                              httpx_client=httpx.Client(transport=httpx.MockTransport(lambda _: httpx.Response(500))))
            trace = Trace(client)
            analyze(*fixtures("simple"), DemoGateway(trace), trace)
            client.flush()
            spans = exporter.get_finished_spans()
        provider.shutdown()
        root = next(x for x in spans if x.name == "contract-analysis")
        self.assertEqual(len(spans), 6)
        self.assertTrue(all(x.context.trace_id == root.context.trace_id for x in spans))
        self.assertTrue(all(x.parent.span_id == root.context.span_id for x in spans if x != root))

    def test_live_sdk_request_mocked_http(self):
        seen = []
        def respond(request):
            body = json.loads(request.content)
            seen.append(body)
            self.assertTrue(body["response_format"]["json_schema"]["strict"])
            definition = body["response_format"]["json_schema"]["schema"]
            self.assertFalse(definition["additionalProperties"])
            for d in definition.get("$defs", {}).values():
                self.assertFalse(d["additionalProperties"])
            content = body["messages"][1]["content"]
            if len(seen) <= 2:
                image = content[1]["image_url"]
                self.assertTrue(image["url"].startswith("data:image/png;base64,"))
                value = {"text": f"Texto {len(seen)}", "unreadable_regions": []}
            elif len(seen) == 3:
                self.assertEqual(json.loads(content)["original"], "Texto 1")
                value = {"clause_links": [{"original_section": "2", "amendment_section": "2",
                                           "topic": "Honorarios", "purpose": "Fijar valor"}],
                         "document_relation": "mismo acuerdo", "comparable": True, "coverage": "partial"}
            else:
                self.assertEqual(json.loads(content)["context_map"]["clause_links"][0]["topic"], "Honorarios")
                value = {"sections_changed": ["2"], "topics_touched": ["Honorarios"],
                         "summary_of_the_change": "MODIFICACIÓN"}
            return httpx.Response(200, json={"id": "chatcmpl-mock", "object": "chat.completion",
                "created": 1, "model": "gpt-4o", "choices": [{"index": 0, "finish_reason": "stop",
                 "message": {"role": "assistant", "content": json.dumps(value)}}],
                "usage": {"prompt_tokens": 30, "completion_tokens": 15, "total_tokens": 45}})
        fake = FakeLangfuse()
        trace = Trace(fake, capture_content=True)
        with httpx.Client(transport=httpx.MockTransport(respond)) as client:
            provider = lambda **kwargs: ChatOpenAI(api_key="sk-testing-not-a-credential", http_client=client, **kwargs)
            with patch("langchain_openai.ChatOpenAI", side_effect=provider):
                result = analyze(*fixtures("simple"), OpenAIGateway(trace, "gpt-4o", "gpt-4o"), trace)
        self.assertEqual(len(seen), 4)
        self.assertEqual(result.sections_changed, ["2"])
        self.assertEqual(fake.spans[1]["usage_details"]["total_tokens"], 45)
        self.assertIn("Texto 1", json.dumps(fake.spans))
        self.assertNotIn("base64,", json.dumps(fake.spans))


if __name__ == "__main__":
    unittest.main()
