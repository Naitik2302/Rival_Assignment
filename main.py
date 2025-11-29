import json
import os
from function import analyze_api_logs

def main():
    # Load sample data
    sample_path = os.path.join('tests', 'test_data', 'sample_test_data_small.json')
    try:
        with open(sample_path, 'r') as f:
            logs = json.load(f)
    except FileNotFoundError:
        print(f"Error: Could not find sample data at {sample_path}")
        return

    print(f"Processing {len(logs)} logs from {sample_path}...")
    
    # Run analysis
    result = analyze_api_logs(logs)
    
    # Write result to file
    output_path = 'output.json'
    with open(output_path, 'w') as f:
        json.dump(result, f, indent=2)
    
    print(f"Analysis complete. Results written to {output_path}")

if __name__ == "__main__":
    main()
