# Configuration Constants

# Performance Thresholds (ms)
THRESHOLD_SLOW = 500
THRESHOLD_HIGH = 1000
THRESHOLD_CRITICAL = 2000

# Error Rate Thresholds (percentage)
ERROR_RATE_MEDIUM = 5.0
ERROR_RATE_HIGH = 10.0
ERROR_RATE_CRITICAL = 15.0

# Cost Constants (USD)
COST_PER_REQUEST = 0.0001
COST_PER_MS = 0.000002
COST_MEMORY_TIER_1 = 0.00001  # 0-1KB
COST_MEMORY_TIER_2 = 0.00005  # 1-10KB
COST_MEMORY_TIER_3 = 0.0001   # 10KB+

# Rate Limits
RATE_LIMITS = {
    "per_user": {
        "requests_per_minute": 100,
        "requests_per_hour": 1000
    },
    "per_endpoint": {
        "requests_per_minute": 500,
        "requests_per_hour": 5000
    }
}
