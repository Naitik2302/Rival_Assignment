import unittest
import json
import os
import sys

# Add parent directory to path to import function
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from function import analyze_api_logs
import config

class TestAnalyzeApiLogs(unittest.TestCase):
    def setUp(self):
        self.test_data_dir = os.path.join(os.path.dirname(__file__), 'test_data')

    def load_sample(self, filename):
        path = os.path.join(self.test_data_dir, filename)
        with open(path, 'r') as f:
            return json.load(f)

    def test_analyze_api_logs_basic(self):
        logs = self.load_sample('sample_small.json')
        result = analyze_api_logs(logs)
        
        # Check summary
        self.assertEqual(result['summary']['total_requests'], 3)
        self.assertAlmostEqual(result['summary']['error_rate_percentage'], 33.3, places=1)
        
        # Check endpoint stats
        users_ep = next(ep for ep in result['endpoint_stats'] if ep['endpoint'] == '/api/users')
        self.assertEqual(users_ep['request_count'], 2)
        self.assertEqual(users_ep['avg_response_time_ms'], 500122.5)
        
        # Check cost analysis
        self.assertIn('cost_analysis', result)
        self.assertGreater(result['cost_analysis']['total_cost_usd'], 0)

    def test_rate_limiting_detection(self):
        # Create logs that violate rate limits
        # Limit: 100 per minute for user
        logs = []
        base_time = "2025-01-15T10:00:00Z"
        for i in range(105):
            logs.append({
                "timestamp": base_time,
                "endpoint": "/api/test",
                "method": "GET",
                "response_time_ms": 100,
                "status_code": 200,
                "user_id": "spammer_user",
                "request_size_bytes": 100,
                "response_size_bytes": 100
            })
            
        result = analyze_api_logs(logs)
        violations = result['rate_limit_violations']['user_violations']
        self.assertGreater(len(violations), 0)
        self.assertEqual(violations[0]['user_id'], 'spammer_user')
        self.assertEqual(violations[0]['violation_type'], 'per_minute')

    def test_performance_issue_detection(self):
        logs = [
            {
                "timestamp": "2025-01-15T10:00:00Z",
                "endpoint": "/api/slow",
                "method": "GET",
                "response_time_ms": 2500, # Critical
                "status_code": 200,
                "user_id": "u1",
                "request_size_bytes": 100,
                "response_size_bytes": 100
            }
        ]
        result = analyze_api_logs(logs)
        issues = result['performance_issues']
        self.assertEqual(len(issues), 1)
        self.assertEqual(issues[0]['endpoint'], '/api/slow')
        self.assertEqual(issues[0]['severity'], 'critical')

if __name__ == '__main__':
    unittest.main()
