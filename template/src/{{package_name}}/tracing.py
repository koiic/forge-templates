"""OpenTelemetry traces: one per request, showing each search, model call and token count."""

from fastapi import FastAPI
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from opentelemetry.sdk.resources import SERVICE_NAME, Resource
from opentelemetry.sdk.trace import SpanProcessor, TracerProvider
from pydantic_ai import Agent
from pydantic_ai.models.instrumented import InstrumentationSettings


def configure_tracing(app: FastAPI, processor: SpanProcessor, *, include_content: bool) -> None:
    provider = TracerProvider(resource=Resource.create({SERVICE_NAME: app.title}))
    provider.add_span_processor(processor)
    FastAPIInstrumentor.instrument_app(
        app,
        tracer_provider=provider,
        excluded_urls="health",
        exclude_spans=["receive", "send"],
    )
    # Content means questions, answers and document text, which can be private.
    Agent.instrument_all(
        InstrumentationSettings(tracer_provider=provider, include_content=include_content)
    )
