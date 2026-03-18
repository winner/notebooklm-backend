import os
import logging
from typing import Optional
from contextlib import contextmanager

logger = logging.getLogger(__name__)


def setup_phoenix_tracing() -> bool:
    phoenix_endpoint = os.getenv("PHOENIX_COLLECTOR_ENDPOINT")
    otel_endpoint = os.getenv("OTEL_EXPORTER_OTLP_ENDPOINT")

    if not phoenix_endpoint and not otel_endpoint:
        logger.info("Phoenix tracing not configured")
        return False

    try:
        from openinference.instrumentation.langchain import LangChainInstrumentor
        from opentelemetry import trace as trace_api
        from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
        from opentelemetry.sdk import trace as trace_sdk
        from opentelemetry.sdk.trace.export import SimpleSpanProcessor
        from opentelemetry.sdk.resources import Resource

        endpoint = otel_endpoint or phoenix_endpoint
        if not endpoint.startswith("http"):
            endpoint = f"http://{endpoint}"

        logger.info(f"Phoenix tracing endpoint: {endpoint}")

        resource = Resource.create({
            "service.name": "notebooklm-agent",
            "service.version": "1.0.0",
            "deployment.environment": os.getenv("ENVIRONMENT", "development")
        })

        tracer_provider = trace_sdk.TracerProvider(resource=resource)
        
        otlp_exporter = OTLPSpanExporter(
            endpoint=endpoint.replace("http://", "").replace("https://", ""),
            insecure=True
        )

        tracer_provider.add_span_processor(SimpleSpanProcessor(otlp_exporter))
        trace_api.set_tracer_provider(tracer_provider)
        LangChainInstrumentor().instrument()

        logger.info("Phoenix tracing configured")
        return True

    except ImportError as e:
        logger.warning(f"Phoenix libs not installed: {e}")
        return False
    except Exception as e:
        logger.error(f"Phoenix setup failed: {e}")
        return False


def get_phoenix_url() -> Optional[str]:
    phoenix_endpoint = os.getenv("PHOENIX_COLLECTOR_ENDPOINT")
    if phoenix_endpoint:
        return phoenix_endpoint.replace(":4317", ":6006").replace(":4318", ":6006")
    return None


@contextmanager
def phoenix_session():
    enabled = setup_phoenix_tracing()
    try:
        yield enabled
    finally:
        if enabled:
            from opentelemetry import trace as trace_api
            tracer_provider = trace_api.get_tracer_provider()
            if hasattr(tracer_provider, 'force_flush'):
                tracer_provider.force_flush()


def log_phoenix_status():
    phoenix_url = get_phoenix_url()
    if phoenix_url:
        logger.info(f"Phoenix UI: {phoenix_url}")
    else:
        logger.info("Phoenix: DISABLED")
