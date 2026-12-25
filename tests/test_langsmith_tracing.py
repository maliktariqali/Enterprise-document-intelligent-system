from contextlib import nullcontext

from app.utils import langsmith_tracing


def test_trace_operation_uses_project(monkeypatch):
    values = {"API_KEY": "test-key", "PROJECT": "edis-local"}
    monkeypatch.setattr(langsmith_tracing, "get_env_var", values.get)
    monkeypatch.setattr(langsmith_tracing, "tracing_is_enabled", lambda: True)
    monkeypatch.setattr(langsmith_tracing, "trace_client", lambda: "test-client")
    calls = {}

    def tracing_context(**kwargs):
        calls["context"] = kwargs
        return nullcontext()

    def trace(*args, **kwargs):
        calls["trace"] = (args, kwargs)
        return nullcontext()

    monkeypatch.setattr(langsmith_tracing, "tracing_context", tracing_context)
    monkeypatch.setattr(langsmith_tracing, "trace", trace)

    with langsmith_tracing.trace_operation("document_chat"):
        pass

    assert calls["context"] == {"client": "test-client", "project_name": "edis-local"}
    assert calls["trace"] == (
        ("document_chat",),
        {"run_type": "chain", "metadata": {}},
    )