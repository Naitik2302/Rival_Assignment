from datetime import datetime
import config

def parse_timestamp(ts_string):
    """Parses an ISO 8601 timestamp string into a datetime object."""
    try:
        # Handle Z for UTC
        if ts_string.endswith('Z'):
            ts_string = ts_string[:-1] + '+00:00'
        return datetime.fromisoformat(ts_string)
    except ValueError:
        return None

def get_memory_cost(response_size_bytes):
    """Calculates memory cost based on response size."""
    if response_size_bytes < 1024:
        return config.COST_MEMORY_TIER_1
    elif response_size_bytes < 10240:
        return config.COST_MEMORY_TIER_2
    else:
        return config.COST_MEMORY_TIER_3

def get_response_time_severity(response_time):
    """Determines severity level for response time."""
    if response_time > config.THRESHOLD_CRITICAL:
        return "critical"
    elif response_time > config.THRESHOLD_HIGH:
        return "high"
    elif response_time > config.THRESHOLD_SLOW:
        return "medium"
    return None

def get_error_rate_severity(error_rate):
    """Determines severity level for error rate."""
    if error_rate > config.ERROR_RATE_CRITICAL:
        return "critical"
    elif error_rate > config.ERROR_RATE_HIGH:
        return "high"
    elif error_rate > config.ERROR_RATE_MEDIUM:
        return "medium"
    return None
