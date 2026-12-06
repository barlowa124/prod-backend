"""OpenTelemetry setup (OTLP exporter). Optional: degrades if packages are absent."""

from __future__ import annotations

from .config import settings

_tracer_provider = None


def setup_tracing(app) -> None:
    """Configure OTLP tracing when enabled and the SDK is installed."""
    if not settings.tracing_enabled:
        return
    try:
        from opentelemetry import trace
        from opentelemetry.sdk.resources import Resource
        from opentelemetry.sdk.trace import TracerProvider
        from opentelemetry.sdk.trace.export import BatchSpanProcessor
        from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
        from opentelemetry.instrumentation.fastapi import FastApiInstrumentor
    except Exception:
        return

    provider = TracerProvider(
        resource=Resource.create({"service.name": settings.service_name})
    )
    try:
        exporter = OTLPSpanExporter(endpoint=settings.otlp_endpoint)
        provider.add_span_processor(BatchSpanProcessor(exporter))
    except Exception:
        pass
    trace.set_tracer_provider(provider)
    FastApiInstrumentor.instrument_app(app, tracer_provider=provider)