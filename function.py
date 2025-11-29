import json
from datetime import datetime, timedelta
from collections import defaultdict
import config
import utils

from typing import List, Dict, Any, Optional, Set, Tuple

def analyze_api_logs(logs: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Analyzes API logs to generate statistics, detect anomalies, and estimate costs.
    
    Args:
        logs (list): A list of dictionaries representing API log entries.
        
    Returns:
        dict: A dictionary containing the analysis results.
    """
    if not logs:
        return {"summary": {}, "endpoint_stats": [], "performance_issues": [], "recommendations": []}

    # Initialize aggregators
    total_requests = 0
    total_response_time = 0
    error_count = 0
    
    min_time = None
    max_time = None
    
    endpoint_stats = defaultdict(lambda: {
        "count": 0,
        "total_time": 0,
        "min_time": float('inf'),
        "max_time": 0,
        "errors": 0,
        "status_codes": defaultdict(int),
        "total_cost": 0.0
    })
    
    user_stats = defaultdict(int)
    hourly_stats = defaultdict(int)
    
    # Cost aggregators
    total_cost_usd = 0.0
    cost_breakdown = {
        "request_costs": 0.0,
        "execution_costs": 0.0,
        "memory_costs": 0.0
    }
    
    # Rate limiting trackers
    # We'll use a simplified bucket approach for this assignment to keep it O(N)
    # Key: (user_id, minute_bucket) -> count
    user_minute_counts = defaultdict(int) 
    user_hour_counts = defaultdict(int)
    endpoint_minute_counts = defaultdict(int)
    endpoint_hour_counts = defaultdict(int)
    
    rate_limit_violations = {
        "user_violations": [],
        "endpoint_violations": [],
        "total_violations": 0
    }
    
    # Helper to track unique violations to avoid duplicates per bucket
    violation_tracker = set()

    for log in logs:
        # Basic validation
        if not isinstance(log, dict):
            continue
            
        timestamp_str = log.get('timestamp')
        endpoint = log.get('endpoint')
        method = log.get('method')
        response_time = log.get('response_time_ms', 0)
        status_code = log.get('status_code')
        user_id = log.get('user_id')
        req_size = log.get('request_size_bytes', 0)
        res_size = log.get('response_size_bytes', 0)
        
        if not timestamp_str or not endpoint:
            continue
            
        # Validate numeric fields are non-negative
        if response_time < 0 or req_size < 0 or res_size < 0:
            continue
            
        # Parse timestamp
        dt = utils.parse_timestamp(timestamp_str)
        if not dt:
            continue
            
        # Update time range
        if min_time is None or dt < min_time:
            min_time = dt
        if max_time is None or dt > max_time:
            max_time = dt
            
        # Core Stats
        total_requests += 1
        total_response_time += response_time
        if 400 <= status_code < 600:
            error_count += 1
            
        # Endpoint Stats
        ep_stat = endpoint_stats[endpoint]
        ep_stat["count"] += 1
        ep_stat["total_time"] += response_time
        ep_stat["min_time"] = min(ep_stat["min_time"], response_time)
        ep_stat["max_time"] = max(ep_stat["max_time"], response_time)
        if 400 <= status_code < 600:
            ep_stat["errors"] += 1
        ep_stat["status_codes"][status_code] += 1
        
        # User Stats
        if user_id:
            user_stats[user_id] += 1
            
        # Hourly Distribution
        hour_key = dt.strftime("%H:00")
        hourly_stats[hour_key] += 1
        
        # --- Advanced Feature: Cost Estimation ---
        req_cost = config.COST_PER_REQUEST
        exec_cost = response_time * config.COST_PER_MS
        mem_cost = utils.get_memory_cost(res_size)
        
        total_entry_cost = req_cost + exec_cost + mem_cost
        
        total_cost_usd += total_entry_cost
        cost_breakdown["request_costs"] += req_cost
        cost_breakdown["execution_costs"] += exec_cost
        cost_breakdown["memory_costs"] += mem_cost
        
        ep_stat["total_cost"] += total_entry_cost
        
        # --- Advanced Feature: Rate Limiting ---
        # Buckets
        minute_bucket = dt.strftime("%Y-%m-%dT%H:%M")
        hour_bucket = dt.strftime("%Y-%m-%dT%H")
        
        if user_id:
            user_minute_counts[(user_id, minute_bucket)] += 1
            user_hour_counts[(user_id, hour_bucket)] += 1
            
            # Check user limits
            if user_minute_counts[(user_id, minute_bucket)] > config.RATE_LIMITS["per_user"]["requests_per_minute"]:
                v_key = f"user_min_{user_id}_{minute_bucket}"
                if v_key not in violation_tracker:
                    rate_limit_violations["user_violations"].append({
                        "user_id": user_id,
                        "violation_type": "per_minute",
                        "limit": config.RATE_LIMITS["per_user"]["requests_per_minute"],
                        "actual": user_minute_counts[(user_id, minute_bucket)], # Note: this is current count, might increase
                        "timestamp": timestamp_str
                    })
                    violation_tracker.add(v_key)
            
            if user_hour_counts[(user_id, hour_bucket)] > config.RATE_LIMITS["per_user"]["requests_per_hour"]:
                v_key = f"user_hour_{user_id}_{hour_bucket}"
                if v_key not in violation_tracker:
                    rate_limit_violations["user_violations"].append({
                        "user_id": user_id,
                        "violation_type": "per_hour",
                        "limit": config.RATE_LIMITS["per_user"]["requests_per_hour"],
                        "actual": user_hour_counts[(user_id, hour_bucket)],
                        "timestamp": timestamp_str
                    })
                    violation_tracker.add(v_key)

        endpoint_minute_counts[(endpoint, minute_bucket)] += 1
        endpoint_hour_counts[(endpoint, hour_bucket)] += 1
        
        # Check endpoint limits
        # Check endpoint limits
        if endpoint_minute_counts[(endpoint, minute_bucket)] > config.RATE_LIMITS["per_endpoint"]["requests_per_minute"]:
             v_key = f"ep_min_{endpoint}_{minute_bucket}"
             if v_key not in violation_tracker:
                rate_limit_violations["endpoint_violations"].append({
                    "endpoint": endpoint,
                    "violation_type": "per_minute",
                    "limit": config.RATE_LIMITS["per_endpoint"]["requests_per_minute"],
                    "actual": 0, # Placeholder, will update
                    "_bucket_key": (endpoint, minute_bucket), # Temporary key
                    "_bucket_type": "minute"
                })
                violation_tracker.add(v_key)

        if endpoint_hour_counts[(endpoint, hour_bucket)] > config.RATE_LIMITS["per_endpoint"]["requests_per_hour"]:
             v_key = f"ep_hour_{endpoint}_{hour_bucket}"
             if v_key not in violation_tracker:
                rate_limit_violations["endpoint_violations"].append({
                    "endpoint": endpoint,
                    "violation_type": "per_hour",
                    "limit": config.RATE_LIMITS["per_endpoint"]["requests_per_hour"],
                    "actual": 0, # Placeholder
                    "_bucket_key": (endpoint, hour_bucket),
                    "_bucket_type": "hour"
                })
                violation_tracker.add(v_key)


    # --- Post-Processing ---
    
    # Update actual counts for violations to reflect the total count in the bucket
    for v in rate_limit_violations["user_violations"]:
        if v["violation_type"] == "per_minute":
            # Re-derive bucket key from timestamp
            ts = v["timestamp"]
            dt = utils.parse_timestamp(ts)
            if dt:
                mb = dt.strftime("%Y-%m-%dT%H:%M")
                v["actual"] = user_minute_counts[(v["user_id"], mb)]
        elif v["violation_type"] == "per_hour":
             ts = v["timestamp"]
             dt = utils.parse_timestamp(ts)
             if dt:
                hb = dt.strftime("%Y-%m-%dT%H")
                v["actual"] = user_hour_counts[(v["user_id"], hb)]

    for v in rate_limit_violations["endpoint_violations"]:
        bucket_key = v.get("_bucket_key")
        bucket_type = v.get("_bucket_type")
        
        if bucket_key and bucket_type:
            if bucket_type == "minute":
                v["actual"] = endpoint_minute_counts[bucket_key]
            elif bucket_type == "hour":
                v["actual"] = endpoint_hour_counts[bucket_key]
            
            # Remove temporary fields
            del v["_bucket_key"]
            del v["_bucket_type"]

    rate_limit_violations["total_violations"] = len(rate_limit_violations["user_violations"]) + len(rate_limit_violations["endpoint_violations"])


    # Summary
    avg_resp_time = total_response_time / total_requests if total_requests > 0 else 0
    error_rate_global = (error_count / total_requests * 100) if total_requests > 0 else 0
    
    summary = {
        "total_requests": total_requests,
        "time_range": {
            "start": min_time.strftime("%Y-%m-%dT%H:%M:%SZ") if min_time else None,
            "end": max_time.strftime("%Y-%m-%dT%H:%M:%SZ") if max_time else None
        },
        "avg_response_time_ms": round(avg_resp_time, 1),
        "error_rate_percentage": round(error_rate_global, 1)
    }
    
    # Endpoint Stats List & Performance Issues
    final_endpoint_stats = []
    performance_issues = []
    recommendations = []
    
    cost_by_endpoint = []

    for ep, stats in endpoint_stats.items():
        avg_time = stats["total_time"] / stats["count"]
        err_rate = (stats["errors"] / stats["count"]) * 100
        
        # Find most common status
        most_common_status = max(stats["status_codes"], key=stats["status_codes"].get)
        
        final_endpoint_stats.append({
            "endpoint": ep,
            "request_count": stats["count"],
            "avg_response_time_ms": round(avg_time, 1),
            "slowest_request_ms": stats["max_time"],
            "fastest_request_ms": stats["min_time"],
            "error_count": stats["errors"],
            "most_common_status": most_common_status
        })
        
        # Check for performance issues
        sev_time = utils.get_response_time_severity(avg_time)
        if sev_time:
            performance_issues.append({
                "type": "slow_endpoint",
                "endpoint": ep,
                "avg_response_time_ms": round(avg_time, 1),
                "threshold_ms": config.THRESHOLD_SLOW, # Or specific threshold
                "severity": sev_time
            })
            recommendations.append(f"Investigate {ep} performance (avg {round(avg_time)}ms exceeds threshold)")
            
        sev_error = utils.get_error_rate_severity(err_rate)
        if sev_error:
            performance_issues.append({
                "type": "high_error_rate",
                "endpoint": ep,
                "error_rate_percentage": round(err_rate, 1),
                "severity": sev_error
            })
            recommendations.append(f"Alert: {ep} has {round(err_rate, 1)}% error rate")

        # Cost by endpoint
        cost_by_endpoint.append({
            "endpoint": ep,
            "total_cost": round(stats["total_cost"], 4),
            "cost_per_request": round(stats["total_cost"] / stats["count"], 4)
        })

    # Top Users
    sorted_users = sorted(user_stats.items(), key=lambda x: x[1], reverse=True)[:5]
    top_users = [{"user_id": u, "request_count": c} for u, c in sorted_users]
    
    # Construct Final Output
    result = {
        "summary": summary,
        "endpoint_stats": final_endpoint_stats,
        "performance_issues": performance_issues,
        "recommendations": recommendations,
        "hourly_distribution": dict(hourly_stats),
        "top_users_by_requests": top_users,
        "cost_analysis": {
            "total_cost_usd": round(total_cost_usd, 2),
            "cost_breakdown": {k: round(v, 2) for k, v in cost_breakdown.items()},
            "cost_by_endpoint": cost_by_endpoint,
            "optimization_potential_usd": 0.0 # Placeholder as we didn't implement caching analysis
        },
        "rate_limit_violations": rate_limit_violations
    }
    
    return result
