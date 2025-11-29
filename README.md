# Rival.io API Log Analyzer

A serverless function to analyze API logs, detect performance issues, and estimate costs.

## Overview

This project implements a Python function `analyze_api_logs` that processes a list of API log entries and produces a comprehensive analysis report. It includes:
- **Core Analytics:** Request counts, response times, error rates.
- **Performance Issues:** Detection of slow endpoints and high error rates.
- **Advanced Features:**
    1. **Cost Estimation:** Calculates compute and memory costs based on execution time and data size.
    2. **Rate Limiting Analysis:** Identifies users and endpoints that exceed defined rate limits.

## Setup

### Prerequisites
- Python 3.7+

### Installation
1. Clone the repository:
   ```bash
   git clone https://github.com/Naitik2302/Rival_Assignment
   cd rival-assignment
   ```
2. No external dependencies are required for the core function.
3. (Optional) Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

## Usage

You can import the function and pass a list of log dictionaries:

```python
import json
from function import analyze_api_logs

# Load logs
with open('logs.json', 'r') as f:
    logs = json.load(f)

# Analyze
result = analyze_api_logs(logs)

# Print result
print(json.dumps(result, indent=2))
```

## Running Tests

The project uses the standard `unittest` framework.

To run all tests:
```bash
python -m unittest discover tests
```

## Complexity Analysis

### Time Complexity
**O(N)**, where N is the number of log entries.
- The function iterates through the logs exactly once.
- All dictionary lookups and updates are O(1) on average.
- Sorting top users is O(U log U) where U is the number of unique users. Since U <= N, this is bounded by O(N log N), but typically U is much smaller than N.

### Space Complexity
**O(U + E)**, where U is the number of unique users and E is the number of unique endpoints.
- We store statistics for each endpoint and user.
- In the worst case (every log has a unique user/endpoint), space is O(N).

## Design Decisions

See [DESIGN.md](DESIGN.md) for details on the chosen advanced features, trade-offs, and scalability considerations.

