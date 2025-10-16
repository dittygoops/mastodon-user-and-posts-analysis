import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from collections import defaultdict
import networkx as nx

def load_friendship_network(csv_file):
    df = pd.read_csv(csv_file)
    edges = []
    
    for _, row in df.iterrows():
        if pd.notna(row['Source']) and pd.notna(row['Target']):
            edges.append((row['Source'], row['Target']))
    
    return edges

def build_networkx_graph(edges):
    G = nx.Graph()
    G.add_edges_from(edges)
    return G

def calculate_clustering_coefficient(G):
    local_clustering = nx.clustering(G)
    return local_clustering

def create_clustering_distribution_histogram(local_clustering, title="Friendship Network Clustering Coefficient Distribution"):
    clustering_values = list(local_clustering.values())
    
    plt.figure(figsize=(12, 8))
    
    n_bins = min(50, len(set(clustering_values)))
    plt.hist(clustering_values, bins=n_bins, alpha=0.7, color='lightgreen', edgecolor='black')
    
    plt.xlabel('Clustering Coefficient', fontsize=12)
    plt.ylabel('Frequency (Number of Nodes)', fontsize=12)
    plt.title(title, fontsize=14, fontweight='bold')
    
    plt.grid(True, alpha=0.3)
    
    mean_clustering = np.mean(clustering_values)
    median_clustering = np.median(clustering_values)
    max_clustering = np.max(clustering_values)
    min_clustering = np.min(clustering_values)
    
    stats_text = f'Mean Clustering: {mean_clustering:.3f}\nMedian Clustering: {median_clustering:.3f}\nMax Clustering: {max_clustering:.3f}\nMin Clustering: {min_clustering:.3f}\nTotal Nodes: {len(clustering_values)}'
    
    plt.text(0.7, 0.7, stats_text, transform=plt.gca().transAxes, 
             bbox=dict(boxstyle='round', facecolor='lightblue', alpha=0.8),
             fontsize=10, verticalalignment='top')
    
    plt.tight_layout()
    return plt

def main():
    csv_file = 'friendship_network.csv'
    
    print("Loading friendship network from CSV...")
    edges = load_friendship_network(csv_file)
    print(f"Loaded {len(edges)} edges")
    
    print("Building NetworkX graph...")
    G = build_networkx_graph(edges)
    print(f"Graph has {G.number_of_nodes()} nodes and {G.number_of_edges()} edges")
    
    print("Calculating clustering coefficients...")
    local_clustering = calculate_clustering_coefficient(G)
    
    clustering_values = list(local_clustering.values())
    print(f"Average clustering coefficient: {np.mean(clustering_values):.4f}")
    print(f"Median clustering coefficient: {np.median(clustering_values):.4f}")
    print(f"Max clustering coefficient: {max(clustering_values):.4f}")
    print(f"Min clustering coefficient: {min(clustering_values):.4f}")
    
    print("Creating clustering coefficient distribution histogram...")
    plt = create_clustering_distribution_histogram(local_clustering)
    
    output_file = 'friendship_network_clustering_distribution.png'
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    print(f"Clustering distribution histogram saved as: {output_file}")
    
    plt.show()
    
    print("\nClustering Coefficient Summary:")
    print("Node ID\tClustering Coefficient")
    print("-" * 40)
    for node, clustering in sorted(local_clustering.items(), key=lambda x: x[1], reverse=True)[:10]:
        print(f"{node}\t{clustering:.4f}")
    
    if len(local_clustering) > 10:
        print(f"... and {len(local_clustering) - 10} more nodes")

if __name__ == "__main__":
    main()