import matplotlib.pyplot as plt
import numpy as np

import json
import argparse
import os

def load_data_from_json(file_path, test_name):
    """Load data from a JSON file."""
    if not file_path or not os.path.exists(file_path):
        return None
    with open(file_path, 'r') as file:
        data = json.load(file)
    data = data["results"].get(test_name, [])
    data = [item["time_use"][0] for item in data]
    data = [x if not (x == "error") else np.nan for x in data]
    return data


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Plot benchmark results from JSON files.')
    parser.add_argument('-f', '--fullcache', type=str, help='Path to the full cache JSON file.')
    parser.add_argument('-n', '--nonecache', type=str, help='Path to the none cache JSON file.')
    parser.add_argument('-j', '--neo4j', type=str, help='Path to the neo4j JSON file.')
    parser.add_argument('-o', '--output', type=str, default='benchmark_plot.png', help='Output file name for the plot.')
    args = parser.parse_args()

    # Check if at least one data source is provided
    if not any([args.fullcache, args.nonecache, args.neo4j]):
        print("Error: At least one data source must be provided (-f, -n, or -j)")
        parser.print_help()
        exit(1)

    # Define data groups with their parameters
    data_groups = [
        {'name': 'Full Cache', 'arg': args.fullcache, 'color': 'tab:blue', 'marker': 'o', 'key': 'fullcache'},
        {'name': 'None Cache', 'arg': args.nonecache, 'color': 'tab:orange', 'marker': 's', 'key': 'nonecache'},
        {'name': 'Neo4j', 'arg': args.neo4j, 'color': 'tab:green', 'marker': '^', 'key': 'neo4j'}
    ]

    fig, axes = plt.subplots(2, 2, figsize=(15, 10))
    fig.suptitle('Benchmark Comparison', fontsize=16, fontweight='bold')
    pos = [(0, 0), (0, 1), (1, 0), (1, 1)]
    
    # Load data from JSON files
    for test_group in range(1, 5):
        available_data = []
        
        # Load data for each group
        for group in data_groups:
            if group['arg']:  # Only process if argument is provided
                data = load_data_from_json(group['arg'], f'q{test_group}')
                if data is not None:
                    available_data.append((group['name'], data, group))
                    print(f"Group {test_group} {group['name']}: {data}")
        
        if not available_data:
            print(f"Group {test_group}: No data available")
            continue
            
        # Get the length from the first available dataset
        test_cases = range(1, len(available_data[0][1]) + 1)
        position = pos[test_group - 1]
        
        # Plot each available group
        for name, data, group in available_data:
            axes[position].plot(test_cases, data, f"{group['marker']}-", 
                              label=name, linewidth=2, color=group['color'])
            
        axes[position].set_xlabel(f'Test Case q{test_group}')
        axes[position].set_ylabel('Time (seconds)')
        axes[position].set_title('Line Plot Comparison')
        axes[position].legend()
        axes[position].grid(True, alpha=0.3)

    plt.tight_layout()
    plt.savefig(args.output, dpi=300, bbox_inches='tight')
    plt.show()
    
    print("=== Benchmark Summary ===")
    for test_group in range(1, 5):
        summary_parts = []
        
        for group in data_groups:
            if group['arg']:  # Only process if argument is provided
                data = load_data_from_json(group['arg'], f'q{test_group}')
                if data is not None:
                    summary_parts.append(f"{group['name']} Mean: {np.mean(data):.2f}s")
        
        if summary_parts:
            print(f"Group {test_group} - {', '.join(summary_parts)}")
