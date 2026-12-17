"""Use one Langfuse trace for all stages; never include image bytes or credentials."""
from contextlib import contextmanager
from time import perf_counter


class Trace:
    def __init__(self, client=None, capture_content=False):
        self.client = client
        self.capture_content = capture_content

    def payload(self, value):
        return value if self.capture_content else {"content": "not captured"}

    @contextmanager
    def stage(self, name, inputs=None, model=None):
        start = perf_counter()
        if self.client is None:
            yield lambda **_: None
            return
        kwargs = {"name": name, "input": inputs}
        if model:
            kwargs.update(as_type="generation", model=model)
        with self.client.start_as_current_observation(**kwargs) as span:
            try:
                yield span.update
            except Exception as exc:
                span.update(level="ERROR", status_message=type(exc).__name__)
                raise
            finally:
                span.update(metadata={"latency_ms": round((perf_counter() - start) * 1000, 2)})
