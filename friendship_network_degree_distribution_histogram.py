import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from collections import defaultdict

def load_friendship_network(csv_file):
    df = pd.read_csv(csv_file)
    edges = []
    
    for _, row in df.iterrows():
        if pd.notna(row['Source']) and pd.notna(row['Target']):
            edges.append((row['Source'], row['Target']))
    
    return edges

def calculate_degree_distribution(edges):
    degree_count = defaultdict(int)
    
    for source, target in edges:
        degree_count[source] += 1
        degree_count[target] += 1
    
    return degree_count

def create_degree_distribution_histogram(degree_count, title="Friendship Network Degree Distribution"):
    degrees = list(degree_count.values())
    
    plt.figure(figsize=(15, 8))
    
    max_degree = max(degrees)
    
    if max_degree <= 20:
        bins = np.arange(0.5, max_degree + 1.5, 0.5)
    else:
        low_degree_bins = np.arange(0.5, 21.5, 0.5)
        high_degree_bins = np.arange(21, max_degree + 1, 2)
        bins = np.concatenate([low_degree_bins, high_degree_bins])
    
    plt.hist(degrees, bins=bins, alpha=0.7, color='skyblue', edgecolor='black')
    
    plt.xlabel('Degree (Number of Connections)', fontsize=12)
    plt.ylabel('Frequency (Number of Nodes)', fontsize=12)
    plt.title(title, fontsize=14, fontweight='bold')
    
    plt.grid(True, alpha=0.3)
    
    mean_degree = np.mean(degrees)
    median_degree = np.median(degrees)
    max_degree = np.max(degrees)
    min_degree = np.min(degrees)
    
    stats_text = f'Mean Degree: {mean_degree:.2f}\nMedian Degree: {median_degree:.1f}\nMax Degree: {max_degree}\nMin Degree: {min_degree}\nTotal Nodes: {len(degrees)}'
    
    plt.text(0.7, 0.7, stats_text, transform=plt.gca().transAxes, 
             bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.8),
             fontsize=10, verticalalignment='top')
    
    plt.tight_layout()
    return plt

def main():
   
    csv_file = 'friendship_network.csv'
    
    print("Loading friendship network from CSV...")
    edges = load_friendship_network(csv_file)
    print(f"Loaded {len(edges)} edges")
    
    print("Calculating degree distribution...")
    degree_count = calculate_degree_distribution(edges)
    
    degrees = list(degree_count.values())
    print(f"Number of nodes: {len(degree_count)}")
    print(f"Number of edges: {len(edges)}")
    print(f"Average degree: {np.mean(degrees):.2f}")
    print(f"Maximum degree: {max(degrees)}")
    print(f"Minimum degree: {min(degrees)}")
    
    print("Creating degree distribution histogram...")
    plt = create_degree_distribution_histogram(degree_count)
    
    output_file = 'friendship_network_degree_distribution.png'
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    print(f"Histogram saved as: {output_file}")
    
    plt.show()
    
    print("\nDegree Distribution Summary:")
    print("Degree\tCount")
    print("-" * 20)
    for degree in sorted(set(degrees)):
        count = degrees.count(degree)
        print(f"{degree}\t{count}")

if __name__ == "__main__":
    main()
