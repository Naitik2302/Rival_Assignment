import unittest
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from function import analyze_api_logs

class TestEdgeCases(unittest.TestCase):
    def test_empty_logs(self):
        result = analyze_api_logs([])
        self.assertEqual(result['summary'], {})
        self.assertEqual(result['endpoint_stats'], [])

    def test_malformed_logs(self):
        logs = [
            {"timestamp": "invalid", "endpoint": "/api/test"}, # Invalid TS
            {"no_timestamp": "here"}, # Missing fields
            "not a dict", # Invalid type
            {
                "timestamp": "2025-01-15T10:00:00Z",
                "endpoint": "/api/good",
                "response_time_ms": 100,
                "status_code": 200
            }
        ]
        result = analyze_api_logs(logs)
        self.assertEqual(result['summary']['total_requests'], 1)
        self.assertEqual(result['endpoint_stats'][0]['endpoint'], '/api/good')

    def test_single_log(self):
        logs = [{
            "timestamp": "2025-01-15T10:00:00Z",
            "endpoint": "/api/single",
            "method": "GET",
            "response_time_ms": 100,
            "status_code": 200,
            "user_id": "u1"
        }]
        result = analyze_api_logs(logs)
        self.assertEqual(result['summary']['total_requests'], 1)
        self.assertEqual(result['endpoint_stats'][0]['request_count'], 1)

if __name__ == '__main__':
    unittest.main()
