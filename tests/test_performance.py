import time
import random
import datetime
import unittest
from function import analyze_api_logs

class TestPerformance(unittest.TestCase):
    def generate_large_dataset(self, count=10000):
        logs = []
        base_time = datetime.datetime(2025, 1, 15, 10, 0, 0)
        endpoints = ["/api/users", "/api/payments", "/api/products", "/api/auth", "/api/search"]
        methods = ["GET", "POST", "PUT", "DELETE"]
        
        for i in range(count):
            logs.append({
                "timestamp": (base_time + datetime.timedelta(milliseconds=i*100)).isoformat() + "Z",
                "endpoint": random.choice(endpoints),
                "method": random.choice(methods),
                "response_time_ms": random.randint(10, 2500),
                "status_code": random.choice([200, 201, 400, 401, 404, 500]),
                "user_id": f"user_{random.randint(1, 100)}",
                "request_size_bytes": random.randint(100, 5000),
                "response_size_bytes": random.randint(100, 10000)
            })
        return logs

    def test_performance_10k_logs(self):
        logs = self.generate_large_dataset(10000)
        
        start_time = time.time()
        result = analyze_api_logs(logs)
        end_time = time.time()
        
        duration = end_time - start_time
        print(f"\nProcessed 10,000 logs in {duration:.4f} seconds")
        
        self.assertLess(duration, 2.0, "Performance test failed: Took longer than 2 seconds")
        self.assertEqual(result['summary']['total_requests'], 10000)

if __name__ == '__main__':
    unittest.main()
