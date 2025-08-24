# Vibe Monitor - Complete Monitoring Solution

A comprehensive monitoring solution built with FastAPI, Prometheus, Grafana, and distributed tracing using OpenTelemetry and Jaeger.

## 🎯 Overview

This project demonstrates a complete observability stack for a Python FastAPI service, including:

- **Metrics**: Request counts, latency, and business logic duration
- **Logs**: Structured logging with Loki integration
- **Traces**: Distributed tracing with Jaeger
- **Visualization**: Grafana dashboards for all observability data

## 🏗️ Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   FastAPI App   │    │   Prometheus    │    │     Grafana     │
│   (Port 8000)   │◄──►│   (Port 9090)   │◄──►│   (Port 3000)   │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         │                       │                       │
         ▼                       ▼                       ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│     Jaeger      │    │      Loki       │    │    Promtail     │
│   (Port 16686)  │    │   (Port 3100)   │    │   (Port 9080)   │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

## 🚀 Quick Start

### Prerequisites

- Docker and Docker Compose
- Python 3.11+ (for local development)

### 1. Start the Monitoring Stack

```bash
# Start all services
docker-compose up -d

# Check service status
docker-compose ps
```

### 2. Access the Services

- **FastAPI Service**: http://localhost:8000
- **Grafana**: http://localhost:3000 (admin/admin)
- **Prometheus**: http://localhost:9090
- **Jaeger**: http://localhost:16686

### 3. Generate Traffic

```bash
# Install traffic simulator dependencies
pip install aiohttp

# Run traffic simulation
python traffic_simulator.py --duration 300 --users 10
```

## 📊 What You'll See

### Grafana Dashboard

The dashboard includes:

1. **Request Rate**: Requests per second over time
2. **95th Percentile Response Time**: Latency distribution
3. **Total Requests by Endpoint**: Request volume breakdown
4. **Average Business Logic Duration**: Performance metrics
5. **Application Logs**: Real-time log stream

### Jaeger Traces

- Complete request traces with spans
- Database operation simulation
- Business logic breakdown
- Error tracking

### Prometheus Metrics

- `http_requests_total`: Request count by method, endpoint, status
- `http_request_duration_seconds`: Response time histograms
- `business_logic_duration_seconds`: Custom business metrics

## 🔧 Configuration

### FastAPI Service (`app.py`)

The service includes:

- **OpenTelemetry Instrumentation**: Automatic tracing and metrics
- **Custom Metrics**: Business logic duration tracking
- **Structured Logging**: JSON-formatted logs
- **Error Simulation**: 10% error rate for demonstration

### Prometheus (`prometheus.yml`)

- Scrapes metrics from FastAPI service every 5 seconds
- Collects metrics from all monitoring components

### Grafana

- **Auto-provisioned datasources**: Prometheus and Loki
- **Pre-configured dashboard**: Vibe Monitor Dashboard
- **Log visualization**: Real-time log streaming

## 🧪 Testing the Service

### Manual Testing

```bash
# Health check
curl http://localhost:8000/health

# Get data
curl http://localhost:8000/api/data

# Process data
curl -X POST http://localhost:8000/api/process 
  -H "Content-Type: application/json" 
  -d '{"data": [{"id": 1, "name": "test", "value": 42}]}'

# View metrics
curl http://localhost:8000/metrics
```

### Automated Testing

The traffic simulator creates realistic load patterns:

- **Ramp-up phase**: Gradually increasing load
- **Steady state**: Consistent load
- **Ramp-down phase**: Decreasing load
- **Error simulation**: Occasional failures
- **Performance variation**: Variable response times

## 📈 Monitoring Features

### Metrics

- **Request Rate**: Monitor traffic patterns
- **Response Time**: Track performance
- **Error Rate**: Identify issues
- **Business Metrics**: Custom application metrics

### Logs

- **Structured Logging**: JSON format for easy parsing
- **Request Logging**: All requests logged with metadata
- **Error Logging**: Detailed error information
- **Performance Logging**: Slow request identification

### Traces

- **Distributed Tracing**: End-to-end request tracking
- **Span Attributes**: Rich metadata on each operation
- **Error Tracking**: Exception details in traces
- **Performance Analysis**: Identify bottlenecks

## 🛠️ Development

### Local Development

```bash
# Install dependencies
pip install -r requirements.txt

# Run the service locally
python app.py

# Run traffic simulator
python traffic_simulator.py
```

### Adding New Endpoints

1. Add the endpoint to `app.py`
2. The middleware automatically instruments it
3. Metrics and traces are collected automatically
4. Logs are structured and sent to Loki

### Custom Metrics

```python
from prometheus_client import Counter, Histogram

# Define custom metrics
CUSTOM_METRIC = Counter('custom_metric_total', 'Description')

# Use in your code
CUSTOM_METRIC.inc()
```

## 🔍 Troubleshooting

### Common Issues

1. **Port conflicts**: Ensure ports 8000, 3000, 9090, 16686 are available
2. **Docker issues**: Check `docker-compose logs` for errors
3. **No metrics**: Verify Prometheus can reach the FastAPI service
4. **No traces**: Check Jaeger is running and accessible

### Debug Commands

```bash
# Check service logs
docker-compose logs app

# Check Prometheus targets
curl http://localhost:9090/api/v1/targets

# Check Jaeger services
curl http://localhost:16686/api/services

# Check Loki readiness
curl http://localhost:3100/ready
```

## 📚 Learning Resources

- [OpenTelemetry Python](https://opentelemetry.io/docs/languages/python/)
- [Prometheus Metrics](https://prometheus.io/docs/concepts/metric_types/)
- [Grafana Dashboards](https://grafana.com/docs/grafana/latest/dashboards/)
- [Jaeger Tracing](https://www.jaegertracing.io/docs/)

## 🎥 Demo Recording Guide

For the assignment submission, record a 3-5 minute demo showing:

1. **Setup**: Starting the monitoring stack
2. **Service Overview**: Show the FastAPI service endpoints
3. **Traffic Generation**: Run the traffic simulator
4. **Grafana Dashboard**: Show metrics, logs, and traces
5. **Jaeger Traces**: Demonstrate distributed tracing
6. **Explanation**: Brief overview of the architecture

## 📝 Assignment Checklist

- ✅ FastAPI service with monitoring endpoints
- ✅ Prometheus + Grafana setup
- ✅ Traffic simulation
- ✅ Metrics visualization (request count, latency)
- ✅ Log visualization
- ✅ Trace visualization
- ✅ Docker Compose configuration
- ✅ Documentation

## 🤝 Contributing

This is a demonstration project for monitoring and observability. Feel free to extend it with:

- Additional metrics
- Custom dashboards
- Alerting rules
- More complex business logic
- Additional services

---

**Built for monitoring and observability demonstration** 🚀
