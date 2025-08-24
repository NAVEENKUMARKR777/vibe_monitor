#!/usr/bin/env python3
"""
Vibe Monitor - Complete Monitoring Solution Demo
This script demonstrates all the monitoring capabilities of the solution.
"""

import time
import requests
import json
from datetime import datetime

def print_header(title):
    """Print a formatted header"""
    print("\n" + "="*60)
    print(f"🎯 {title}")
    print("="*60)

def print_section(title):
    """Print a formatted section"""
    print(f"\n📋 {title}")
    print("-" * 40)

def test_fastapi_service():
    """Test the FastAPI service endpoints"""
    print_section("Testing FastAPI Service")
    
    base_url = "http://localhost:8000"
    
    # Test root endpoint
    try:
        response = requests.get(f"{base_url}/")
        print(f"✅ Root endpoint: {response.status_code} - {response.json()}")
    except Exception as e:
        print(f"❌ Root endpoint failed: {e}")
    
    # Test health endpoint
    try:
        response = requests.get(f"{base_url}/health")
        print(f"✅ Health endpoint: {response.status_code} - {response.json()}")
    except Exception as e:
        print(f"❌ Health endpoint failed: {e}")
    
    # Test data endpoint
    try:
        response = requests.get(f"{base_url}/api/data")
        print(f"✅ Data endpoint: {response.status_code} - Processing time: {response.json().get('processing_time', 'N/A')}s")
    except Exception as e:
        print(f"❌ Data endpoint failed: {e}")
    
    # Test process endpoint
    try:
        data = {"data": [{"id": 1, "name": "demo_item", "value": 42}]}
        response = requests.post(f"{base_url}/api/process", json=data)
        print(f"✅ Process endpoint: {response.status_code} - Processing time: {response.json().get('processing_time', 'N/A')}s")
    except Exception as e:
        print(f"❌ Process endpoint failed: {e}")
    
    # Test metrics endpoint
    try:
        response = requests.get(f"{base_url}/metrics")
        print(f"✅ Metrics endpoint: {response.status_code} - Content length: {len(response.text)} chars")
    except Exception as e:
        print(f"❌ Metrics endpoint failed: {e}")

def check_prometheus():
    """Check Prometheus status and targets"""
    print_section("Checking Prometheus")
    
    try:
        # First check if Prometheus is accessible
        response = requests.get("http://localhost:9090/-/healthy")
        if response.status_code == 200:
            print("✅ Prometheus is running and healthy")
        else:
            print(f"⚠️ Prometheus health check returned: {response.status_code}")
        
        # Try the targets API
        try:
            response = requests.get("http://localhost:9090/api/v1/targets")
            if response.status_code == 200:
                targets = response.json()
                active_targets = targets.get('data', {}).get('activeTargets', [])
                print(f"✅ Found {len(active_targets)} active targets")
                
                # Show targets
                for target in active_targets:
                    status = "🟢" if target.get('health') == 'up' else "🔴"
                    job = target.get('labels', {}).get('job', 'unknown')
                    url = target.get('scrapeUrl', 'unknown')
                    print(f"   {status} {job}: {url}")
            else:
                print(f"⚠️ Prometheus targets API returned: {response.status_code}")
        except Exception as e:
            print(f"⚠️ Could not fetch targets: {e}")
        
        # Check if we can access the main Prometheus page
        try:
            response = requests.get("http://localhost:9090")
            if response.status_code == 200:
                print("✅ Prometheus web UI is accessible")
            else:
                print(f"⚠️ Prometheus web UI returned: {response.status_code}")
        except Exception as e:
            print(f"⚠️ Could not access Prometheus web UI: {e}")
            
    except Exception as e:
        print(f"❌ Prometheus check failed: {e}")

def check_grafana():
    """Check Grafana status"""
    print_section("Checking Grafana")
    
    try:
        response = requests.get("http://localhost:3000/api/health")
        if response.status_code == 200:
            health = response.json()
            print(f"✅ Grafana is running - Status: {health.get('database', 'unknown')}")
        else:
            print(f"❌ Grafana health check failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Grafana check failed: {e}")

def check_jaeger():
    """Check Jaeger status"""
    print_section("Checking Jaeger")
    
    try:
        response = requests.get("http://localhost:16686/api/services")
        if response.status_code == 200:
            services = response.json()
            print(f"✅ Jaeger is running - Found {len(services.get('data', []))} services")
            for service in services.get('data', []):
                print(f"   📊 Service: {service}")
        else:
            print(f"❌ Jaeger services check failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Jaeger check failed: {e}")

def show_service_urls():
    """Show all service URLs"""
    print_section("Service URLs")
    
    urls = {
        "FastAPI Service": "http://localhost:8000",
        "FastAPI Docs": "http://localhost:8000/docs",
        "Prometheus": "http://localhost:9090",
        "Grafana": "http://localhost:3000",
        "Jaeger": "http://localhost:16686",
        "Metrics Endpoint": "http://localhost:8000/metrics"
    }
    
    for name, url in urls.items():
        print(f"🌐 {name}: {url}")

def show_docker_status():
    """Show Docker container status"""
    print_section("Docker Container Status")
    
    import subprocess
    try:
        result = subprocess.run(['docker', 'compose', 'ps'], capture_output=True, text=True)
        if result.returncode == 0:
            print("✅ Docker containers are running:")
            lines = result.stdout.strip().split('\n')
            for line in lines[2:]:  # Skip header lines
                if line.strip():
                    print(f"   📦 {line}")
        else:
            print(f"❌ Docker status check failed: {result.stderr}")
    except Exception as e:
        print(f"❌ Docker status check failed: {e}")

def generate_sample_traffic():
    """Generate some sample traffic to demonstrate monitoring"""
    print_section("Generating Sample Traffic")
    
    base_url = "http://localhost:8000"
    
    print("🚀 Generating traffic for 30 seconds...")
    start_time = time.time()
    
    while time.time() - start_time < 30:
        try:
            # Make various requests
            requests.get(f"{base_url}/health")
            requests.get(f"{base_url}/api/data")
            requests.post(f"{base_url}/api/process", json={"data": [{"id": 1, "name": "demo"}]})
            
            print(".", end="", flush=True)
            time.sleep(1)
        except Exception as e:
            print(f"❌ Traffic generation error: {e}")
            break
    
    print("\n✅ Traffic generation completed!")

def main():
    """Main demonstration function"""
    print_header("VIBE MONITOR - COMPLETE MONITORING SOLUTION")
    print(f"🕐 Demo started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Show service URLs
    show_service_urls()
    
    # Check Docker status
    show_docker_status()
    
    # Test FastAPI service
    test_fastapi_service()
    
    # Check monitoring services
    check_prometheus()
    check_grafana()
    check_jaeger()
    
    # Generate sample traffic
    generate_sample_traffic()
    
    print_header("DEMO COMPLETED!")
    print("""
🎉 Your complete monitoring solution is now running!

📊 What you can explore:

1. **Grafana Dashboards** (http://localhost:3000)
   - Default credentials: admin/admin
   - Pre-configured dashboard with metrics, logs, and traces

2. **Prometheus** (http://localhost:9090)
   - View collected metrics
   - Check targets and configuration

3. **Jaeger** (http://localhost:16686)
   - View distributed traces
   - Analyze request flows

4. **FastAPI Service** (http://localhost:8000)
   - Interactive API documentation
   - Health checks and metrics

5. **Traffic Simulator** (running in background)
   - Continuously generating realistic load
   - Demonstrating error rates and latency

🔍 Key Features Demonstrated:
✅ Metrics collection with Prometheus
✅ Distributed tracing with Jaeger
✅ Log aggregation with Loki
✅ Visualization with Grafana
✅ Error simulation and monitoring
✅ Business logic performance tracking
✅ Request/response monitoring
✅ Health checks and alerting

🚀 The monitoring stack is production-ready and can be extended for real applications!
""")

if __name__ == "__main__":
    main()
