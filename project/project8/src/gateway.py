"""Provider adapter used by the LangChain pipeline."""
import json

from .image_parser import VISION_PROMPT
from .models import ParsedContract


class ModelOutputError(RuntimeError):
    pass


class OpenAIGateway:
    def __init__(self, trace, vision_model, text_model):
        from langchain_openai import ChatOpenAI

        self.trace = trace

        def chat(model, limit):
            # The rubric's GPT-4o uses Chat Completions. Models in the GPT-6
            # family use the Responses API, including the documented successor.
            return ChatOpenAI(model=model, timeout=45, max_retries=1, max_tokens=limit,
                              use_responses_api=model.startswith("gpt-6"), store=False)

        self.vision = chat(vision_model, 8000)
        self.text = chat(text_model, 5000)

    def _invoke(self, name, model, schema, system, payload, trace_input):
        from langchain_core.messages import HumanMessage, SystemMessage

        with self.trace.stage(name, trace_input, model=model.model_name) as update:
            result = model.with_structured_output(
                schema, method="json_schema", strict=True, include_raw=True
            ).invoke([SystemMessage(content=system), HumanMessage(content=payload)])
            usage = result["raw"].usage_metadata or {}
            if usage:
                update(usage_details={kind: usage[key] for kind, key in
                                      (("input_tokens", "input_tokens"), ("output_tokens", "output_tokens"),
                                       ("total_tokens", "total_tokens")) if key in usage})
            if result["parsing_error"] is not None or result["parsed"] is None:
                raise ModelOutputError(f"{name}: o modelo não retornou a estrutura esperada.")
            parsed = result["parsed"]
            update(output=self.trace.payload(parsed.model_dump(mode="json")))
            return parsed

    def transcribe(self, scan, stage):
        content = [{"type": "text", "text": "Transcribe this scan."},
                   {"type": "image_url", "image_url": {"url": scan.data_url(), "detail": "high"}}]
        return self._invoke(stage, self.vision, ParsedContract, VISION_PROMPT,
                            content, scan.metadata())

    def contextualize(self, documents, prompt, schema):
        payload = {key: doc.text for key, doc in documents.items()}
        return self._invoke("contextualization_agent", self.text, schema, prompt,
                            json.dumps(payload, ensure_ascii=False), self.trace.payload(payload))

    def extract(self, bundle, prompt, schema):
        payload = {key: doc.text for key, doc in bundle["documents"].items()}
        payload["context_map"] = bundle["context_map"].model_dump(mode="json")
        return self._invoke("extraction_agent", self.text, schema, prompt,
                            json.dumps(payload, ensure_ascii=False), self.trace.payload(payload))
