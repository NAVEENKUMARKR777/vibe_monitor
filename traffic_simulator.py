#!/usr/bin/env python3
"""
Traffic Simulator for Vibe Monitor Service
Generates realistic load to demonstrate monitoring capabilities
"""

import asyncio
import aiohttp
import random
import time
import json
import logging
from typing import List, Dict, Any

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class TrafficSimulator:
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        self.session = None
        self.endpoints = [
            "/",
            "/health",
            "/api/data",
            "/api/process"
        ]
        
    async def __aenter__(self):
        self.session = aiohttp.ClientSession()
        return self
        
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.session:
            await self.session.close()
    
    async def make_request(self, endpoint: str, method: str = "GET", data: Dict = None) -> Dict[str, Any]:
        """Make a single request to the service"""
        url = f"{self.base_url}{endpoint}"
        start_time = time.time()
        
        try:
            if method == "GET":
                async with self.session.get(url) as response:
                    duration = time.time() - start_time
                    return {
                        "endpoint": endpoint,
                        "method": method,
                        "status": response.status,
                        "duration": duration,
                        "success": response.status < 400
                    }
            elif method == "POST":
                async with self.session.post(url, json=data) as response:
                    duration = time.time() - start_time
                    return {
                        "endpoint": endpoint,
                        "method": method,
                        "status": response.status,
                        "duration": duration,
                        "success": response.status < 400
                    }
        except Exception as e:
            duration = time.time() - start_time
            logger.error(f"Request failed: {endpoint} - {str(e)}")
            return {
                "endpoint": endpoint,
                "method": method,
                "status": 0,
                "duration": duration,
                "success": False,
                "error": str(e)
            }
    
    def generate_process_data(self) -> Dict[str, Any]:
        """Generate random data for the process endpoint"""
        return {
            "data": [
                {"id": i, "name": f"Item {i}", "value": random.randint(1, 100)}
                for i in range(random.randint(1, 5))
            ],
            "metadata": {
                "timestamp": time.time(),
                "source": "traffic_simulator",
                "batch_id": random.randint(1000, 9999)
            }
        }
    
    async def simulate_user_session(self, session_id: int) -> List[Dict[str, Any]]:
        """Simulate a realistic user session"""
        results = []
        
        # Simulate user browsing pattern
        # 1. Visit home page
        results.append(await self.make_request("/"))
        await asyncio.sleep(random.uniform(0.5, 2.0))
        
        # 2. Check health
        results.append(await self.make_request("/health"))
        await asyncio.sleep(random.uniform(0.2, 1.0))
        
        # 3. Get data multiple times (most common action)
        for _ in range(random.randint(1, 3)):
            results.append(await self.make_request("/api/data"))
            await asyncio.sleep(random.uniform(0.3, 1.5))
        
        # 4. Process data (less common action)
        if random.random() < 0.3:  # 30% chance
            data = self.generate_process_data()
            results.append(await self.make_request("/api/process", method="POST", data=data))
            await asyncio.sleep(random.uniform(0.5, 2.0))
        
        return results
    
    async def simulate_load_pattern(self, duration: int = 300, max_concurrent_users: int = 10):
        """Simulate realistic load patterns over time"""
        logger.info(f"Starting traffic simulation for {duration} seconds with max {max_concurrent_users} concurrent users")
        
        start_time = time.time()
        total_requests = 0
        successful_requests = 0
        
        while time.time() - start_time < duration:
            # Simulate varying load throughout the simulation
            current_time = time.time() - start_time
            
            # Create load patterns: ramp up, steady state, ramp down
            if current_time < 60:  # Ramp up phase
                concurrent_users = min(max_concurrent_users, int(current_time / 10) + 1)
            elif current_time < duration - 60:  # Steady state
                concurrent_users = max_concurrent_users
            else:  # Ramp down phase
                remaining_time = duration - current_time
                concurrent_users = max(1, int(remaining_time / 10))
            
            # Create tasks for concurrent users
            tasks = []
            for i in range(concurrent_users):
                task = asyncio.create_task(self.simulate_user_session(i))
                tasks.append(task)
            
            # Wait for all sessions to complete
            session_results = await asyncio.gather(*tasks, return_exceptions=True)
            
            # Process results
            for session_result in session_results:
                if isinstance(session_result, list):
                    for request_result in session_result:
                        total_requests += 1
                        if request_result.get("success", False):
                            successful_requests += 1
                        
                        # Log interesting events
                        if request_result.get("status") >= 400:
                            logger.warning(f"Error response: {request_result}")
                        elif request_result.get("duration", 0) > 1.0:
                            logger.info(f"Slow request: {request_result}")
            
            # Log progress
            elapsed = time.time() - start_time
            success_rate = (successful_requests / total_requests * 100) if total_requests > 0 else 0
            logger.info(f"Progress: {elapsed:.1f}s/{duration}s, Users: {concurrent_users}, "
                       f"Requests: {total_requests}, Success Rate: {success_rate:.1f}%")
            
            # Wait before next batch
            await asyncio.sleep(random.uniform(1, 3))
        
        logger.info(f"Traffic simulation completed!")
        logger.info(f"Total requests: {total_requests}")
        logger.info(f"Successful requests: {successful_requests}")
        logger.info(f"Success rate: {(successful_requests / total_requests * 100):.1f}%")

async def main():
    """Main function to run the traffic simulator"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Traffic Simulator for Vibe Monitor Service")
    parser.add_argument("--url", default="http://localhost:8000", help="Base URL of the service")
    parser.add_argument("--duration", type=int, default=300, help="Simulation duration in seconds")
    parser.add_argument("--users", type=int, default=10, help="Maximum concurrent users")
    
    args = parser.parse_args()
    
    logger.info("Starting Vibe Monitor Traffic Simulator")
    logger.info(f"Target URL: {args.url}")
    logger.info(f"Duration: {args.duration} seconds")
    logger.info(f"Max concurrent users: {args.users}")
    
    async with TrafficSimulator(args.url) as simulator:
        await simulator.simulate_load_pattern(args.duration, args.users)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Traffic simulation interrupted by user")
    except Exception as e:
        logger.error(f"Traffic simulation failed: {e}")
        raise
