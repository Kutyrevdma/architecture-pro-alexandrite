from fastapi import FastAPI
import time

from opentelemetry import trace
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor

# --- OpenTelemetry setup ---
resource = Resource.create({
    "service.name": "service-b"
})

trace.set_tracer_provider(TracerProvider(resource=resource))
tracer = trace.get_tracer(__name__)

otlp_exporter = OTLPSpanExporter(
    endpoint="http://jaeger:4318/v1/traces"
)

span_processor = BatchSpanProcessor(otlp_exporter)
trace.get_tracer_provider().add_span_processor(span_processor)

# --- FastAPI ---
app = FastAPI()
FastAPIInstrumentor.instrument_app(app)


@app.get("/")
def process_order():
    with tracer.start_as_current_span("service-b-processing"):
        time.sleep(0.2)
        return {"status": "processed by service-b"}
