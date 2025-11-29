# Design Document - Rival.io Assignment

## Advanced Features Selection

I have chosen to implement the following two advanced features:

1.  **Option A: Cost Estimation Engine**
    *   **Reasoning:** In serverless architectures, cost visibility is crucial. Developers often need to know how their usage patterns translate to actual costs. This feature provides immediate value by breaking down costs into execution time, request count, and memory usage.
    *   **Implementation:** I will calculate the cost for each request based on the provided formula and aggregate these costs. This fits well with the single-pass processing model I am using for the core statistics.

2.  **Option C: Rate Limiting Analysis**
    *   **Reasoning:** Understanding rate limit violations is essential for API stability and security. It helps identify abusive users or misconfigured clients.
    *   **Implementation:** I will implement a sliding window or bucket-based approach to track request counts per user and endpoint. Given the "offline" nature of analyzing logs (post-factum), I can sort logs by timestamp (if not already sorted) or process them in order to accurately detect when limits were exceeded.

## Trade-offs and Decisions

*   **Single Pass Processing:** I prioritized performance by designing the solution to process the logs in a single pass (O(N)). This allows the function to handle large datasets efficiently without iterating multiple times.
*   **Memory Usage:** To support single-pass processing, I maintain state in dictionaries (hash maps). For a very large number of unique users or endpoints, this could consume significant memory. However, for the scope of this assignment (10,000+ logs), this is a reasonable trade-off for speed.
*   **Timestamp Parsing:** Parsing ISO 8601 timestamps can be slow. I will use `datetime.fromisoformat` (available in Python 3.7+) which is efficient.
*   **Rate Limiting Precision:** For the rate limiting analysis, I will assume the logs are roughly chronological or will handle them in the order they appear. A strict sliding window might be computationally expensive (O(N*M) where M is window size) if implemented naively. I will use a bucketed approach or a simplified window check for efficiency.

## Scalability

To handle 1 million+ logs:
1.  **Streaming:** Instead of loading the entire JSON array into memory, I would use a streaming JSON parser (like `ijson`) to process logs one by one.
2.  **Parallel Processing:** If the logs could be partitioned (e.g., by user_id or endpoint), we could process chunks in parallel using `multiprocessing`.
3.  **Database:** For true scale, logs should be ingested into a time-series database or a data warehouse (like BigQuery or ClickHouse) where aggregations can be done via SQL queries.

## Future Improvements

*   **More Granular Percentiles:** Calculate p95 and p99 response times for better performance insights.
*   **Visualization:** Generate charts or graphs (e.g., using `matplotlib` or returning data for a frontend dashboard).
*   **Configurability:** Allow users to pass a configuration object to override thresholds and rates dynamically.

## Time Spent
Approximate time: 4 hours
