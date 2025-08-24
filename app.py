import logging
import time
import random
from typing import Dict, Any
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import JSONResponse, Response
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST
from opentelemetry import trace
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from opentelemetry.instrumentation.logging import LoggingInstrumentor
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.exporter.jaeger.thrift import JaegerExporter
# Prometheus metrics are handled by prometheus_client directly

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize OpenTelemetry
trace.set_tracer_provider(TracerProvider())
tracer = trace.get_tracer(__name__)

# Configure Jaeger exporter
jaeger_exporter = JaegerExporter(
    agent_host_name="jaeger",
    agent_port=6831,
)
trace.get_tracer_provider().add_span_processor(
    BatchSpanProcessor(jaeger_exporter)
)

# Prometheus metrics are configured via prometheus_client

# Create FastAPI app
app = FastAPI(title="Vibe Monitor Service", version="1.0.0")

# Instrument FastAPI
FastAPIInstrumentor.instrument_app(app)
LoggingInstrumentor().instrument()

# Custom metrics
REQUEST_COUNT = Counter(
    'http_requests_total',
    'Total HTTP requests',
    ['method', 'endpoint', 'status']
)

REQUEST_LATENCY = Histogram(
    'http_request_duration_seconds',
    'HTTP request latency',
    ['method', 'endpoint']
)

BUSINESS_LOGIC_DURATION = Histogram(
    'business_logic_duration_seconds',
    'Business logic execution time',
    ['operation']
)

# Middleware for metrics and logging
@app.middleware("http")
async def metrics_middleware(request: Request, call_next):
    start_time = time.time()
    
    # Log incoming request
    logger.info(f"Incoming request: {request.method} {request.url.path}")
    
    # Create span for request
    with tracer.start_as_current_span(f"{request.method} {request.url.path}") as span:
        span.set_attribute("http.method", request.method)
        span.set_attribute("http.url", str(request.url))
        
        try:
            response = await call_next(request)
            
            # Record metrics
            duration = time.time() - start_time
            REQUEST_COUNT.labels(
                method=request.method,
                endpoint=request.url.path,
                status=response.status_code
            ).inc()
            
            REQUEST_LATENCY.labels(
                method=request.method,
                endpoint=request.url.path
            ).observe(duration)
            
            # Log response
            logger.info(f"Request completed: {request.method} {request.url.path} - {response.status_code} ({duration:.3f}s)")
            
            return response
            
        except Exception as e:
            # Record error metrics
            duration = time.time() - start_time
            REQUEST_COUNT.labels(
                method=request.method,
                endpoint=request.url.path,
                status=500
            ).inc()
            
            REQUEST_LATENCY.labels(
                method=request.method,
                endpoint=request.url.path
            ).observe(duration)
            
            # Log error
            logger.error(f"Request failed: {request.method} {request.url.path} - {str(e)}")
            span.record_exception(e)
            raise

@app.get("/")
async def root():
    """Root endpoint with basic info"""
    logger.info("Root endpoint called")
    return {"message": "Vibe Monitor Service is running!", "version": "1.0.0"}

@app.get("/health")
async def health():
    """Health check endpoint"""
    logger.info("Health check requested")
    return {"status": "healthy", "timestamp": time.time()}

@app.get("/api/data")
async def get_data():
    """Main API endpoint that simulates business logic"""
    with tracer.start_as_current_span("get_data_operation") as span:
        span.set_attribute("operation.type", "data_retrieval")
        
        # Simulate some business logic with variable duration
        start_time = time.time()
        
        # Simulate processing time
        processing_time = random.uniform(0.1, 2.0)
        time.sleep(processing_time)
        
        # Simulate occasional errors
        if random.random() < 0.1:  # 10% error rate
            logger.error("Simulated error in data retrieval")
            span.set_attribute("error", True)
            raise HTTPException(status_code=500, detail="Internal server error")
        
        # Simulate database query
        with tracer.start_as_current_span("database_query") as db_span:
            db_span.set_attribute("db.system", "postgresql")
            db_span.set_attribute("db.operation", "SELECT")
            time.sleep(random.uniform(0.05, 0.3))
        
        # Record business logic duration
        duration = time.time() - start_time
        BUSINESS_LOGIC_DURATION.labels(operation="get_data").observe(duration)
        
        # Log success
        logger.info(f"Data retrieved successfully in {duration:.3f}s")
        
        return {
            "data": [
                {"id": 1, "name": "Item 1", "value": random.randint(1, 100)},
                {"id": 2, "name": "Item 2", "value": random.randint(1, 100)},
                {"id": 3, "name": "Item 3", "value": random.randint(1, 100)}
            ],
            "processing_time": duration,
            "timestamp": time.time()
        }

@app.post("/api/process")
async def process_data(request: Request):
    """Endpoint that processes data and creates more complex traces"""
    with tracer.start_as_current_span("process_data_operation") as span:
        span.set_attribute("operation.type", "data_processing")
        
        # Parse request body
        body = await request.json()
        span.set_attribute("request.data_size", len(str(body)))
        
        start_time = time.time()
        
        # Simulate validation
        with tracer.start_as_current_span("validate_input") as validate_span:
            validate_span.set_attribute("validation.type", "input_validation")
            time.sleep(random.uniform(0.05, 0.2))
            
            if not body.get("data"):
                logger.warning("Invalid input: missing data field")
                raise HTTPException(status_code=400, detail="Missing data field")
        
        # Simulate processing
        with tracer.start_as_current_span("process_business_logic") as process_span:
            process_span.set_attribute("processing.steps", 3)
            
            # Step 1: Transform data
            with tracer.start_as_current_span("transform_data") as transform_span:
                transform_span.set_attribute("transformation.type", "data_format")
                time.sleep(random.uniform(0.1, 0.5))
            
            # Step 2: Apply business rules
            with tracer.start_as_current_span("apply_business_rules") as rules_span:
                rules_span.set_attribute("rules.count", 5)
                time.sleep(random.uniform(0.2, 0.8))
            
            # Step 3: Generate result
            with tracer.start_as_current_span("generate_result") as result_span:
                result_span.set_attribute("result.type", "processed_data")
                time.sleep(random.uniform(0.05, 0.3))
        
        # Record metrics
        duration = time.time() - start_time
        BUSINESS_LOGIC_DURATION.labels(operation="process_data").observe(duration)
        
        logger.info(f"Data processed successfully in {duration:.3f}s")
        
        return {
            "status": "processed",
            "input_size": len(str(body)),
            "processing_time": duration,
            "result": {"processed_items": len(body.get("data", []))}
        }

@app.get("/metrics")
async def metrics():
    """Prometheus metrics endpoint"""
    return Response(content=generate_latest(), media_type=CONTENT_TYPE_LATEST)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
