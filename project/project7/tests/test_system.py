import json
import unittest
from unittest.mock import Mock, patch

from langchain_core.callbacks import BaseCallbackHandler
from langchain_core.runnables import RunnableLambda

from src.agents.orchestrator import build_router
from src.agents.rag_agent import finish
from src.config import ROOT, trace_config
from src.knowledge import read_domain
from src.multi_agent_system import build_system
from src.schemas import DOMAINS, GroundedAnswer, Route


class TraceCapture(BaseCallbackHandler):
    def __init__(self):
        self.starts = []

    def on_chain_start(self, serialized, inputs, *, run_id, parent_run_id=None, **kwargs):
        self.starts.append((kwargs.get("name"), parent_run_id))


class SystemTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.system = build_system(demo=True, cache=False)

    def test_three_separate_collections_with_50_distinct_chunks_each(self):
        for dept in DOMAINS:
            docs = read_domain(dept)
            self.assertEqual(len(docs), 50)
            self.assertEqual(len({d.page_content for d in docs}), 50)
            self.assertTrue(all(d.metadata["department"] == dept for d in docs))

    def test_routing_corpus(self):
        tests = json.loads((ROOT / "test_queries.json").read_text(encoding="utf-8"))
        self.assertGreaterEqual(len(tests), 10)
        for case in tests:
            with self.subTest(case=case):
                result = self.system.ask(case["question"])
                self.assertEqual(result["department"], case["expected_department"])
                self.assertTrue(all(c["department"] == case["expected_department"]
                                    for c in result["citations"]))

    def test_same_term_different_intent(self):
        a = self.system.ask("A tela do contracheque não abre.")
        b = self.system.ask("Como baixar o contracheque?")
        self.assertEqual((a["department"], a["status"]), ("tech", "answered"))
        self.assertEqual((b["department"], b["status"]), ("finance", "answered"))
        self.assertIn("navegador", a["answer"])
        self.assertIn("PDF", b["answer"])

    def test_ambiguous_route_skips_retrieval_and_generation(self):
        capture = TraceCapture()
        result = self.system.ask("Quero pedir férias e reembolso.", {"callbacks": [capture]})
        self.assertEqual(result["status"], "clarify")
        self.assertFalse(result["retrieved_ids"])
        self.assertFalse(any(name and name.startswith(("retrieve_", "generate_")) for name, _ in capture.starts))

    def test_trace_spans_include_intent_selected_agent_retrieval_and_generation(self):
        capture = TraceCapture()
        self.system.ask("Como solicito vacaciones?", {"callbacks": [capture]})
        names = {name for name, parent in capture.starts if parent}
        self.assertTrue({"classify_intent", "route_by_department", "rag_agent_hr",
                         "retrieve_hr", "generate_hr", "validate_sources"} <= names, names)
        self.assertNotIn("retrieve_finance", names)

    def test_router_low_confidence_is_downgraded(self):
        model = Mock()
        model.with_structured_output.return_value = RunnableLambda(
            lambda _: Route(department="finance", confidence=0.5, reason="Incerto"))
        route = build_router(model).invoke({"question": "Pagamento?"})
        self.assertEqual(route.department, "clarify")

    def test_unknown_source_is_rejected(self):
        result = finish({"question": "q", "route": Route(department="hr", confidence=1, reason="x"),
                         "evidence": [{"id": "hr-001"}],
                         "generated": GroundedAnswer(answerable=True, answer="inventado",
                                                     citations=["finance-001"])})
        self.assertEqual(result["status"], "no_evidence")
        self.assertEqual(result["citations"], [])

    def test_credentials_in_questions_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "segredos"):
            self.system.ask("sk-lf-onlyfake123456789")

    def test_real_trace_configuration_uses_langfuse_callback(self):
        env = {"LANGFUSE_PUBLIC_KEY": "pk-lf-fake", "LANGFUSE_SECRET_KEY": "sk-lf-fake",
               "LANGFUSE_HOST": "https://cloud.langfuse.com"}
        with patch.dict("os.environ", env, clear=True), patch("src.config.Langfuse") as client, \
                patch("src.config.CallbackHandler") as handler:
            client.return_value.auth_check.return_value = True
            _, config = trace_config(True)
        self.assertEqual(config["callbacks"], [handler.return_value])
        client.return_value.auth_check.assert_called_once()
        self.assertEqual(client.call_args.kwargs["base_url"], env["LANGFUSE_HOST"])


if __name__ == "__main__":
    unittest.main()
