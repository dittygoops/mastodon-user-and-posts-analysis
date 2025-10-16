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

def calculate_betweenness_centrality(G):
    betweenness_centrality = nx.betweenness_centrality(G)
    return betweenness_centrality

def create_betweenness_distribution_histogram(betweenness_centrality, title="Friendship Network Betweenness Centrality Distribution"):
    betweenness_values = list(betweenness_centrality.values())
    
    plt.figure(figsize=(15, 8))
    
    max_betweenness = max(betweenness_values)
    
    if max_betweenness <= 0.1:
        bins = np.arange(0, max_betweenness + 0.001, 0.001)
    else:
        low_betweenness_bins = np.arange(0, 0.1, 0.001)
        high_betweenness_bins = np.arange(0.1, max_betweenness + 0.01, 0.01)
        bins = np.concatenate([low_betweenness_bins, high_betweenness_bins])
    
    plt.hist(betweenness_values, bins=bins, alpha=0.7, color='orange', edgecolor='black')
    
    plt.xlabel('Betweenness Centrality', fontsize=12)
    plt.ylabel('Frequency (Number of Nodes)', fontsize=12)
    plt.title(title, fontsize=14, fontweight='bold')
    
    plt.grid(True, alpha=0.3)
    
    mean_betweenness = np.mean(betweenness_values)
    median_betweenness = np.median(betweenness_values)
    max_betweenness = np.max(betweenness_values)
    min_betweenness = np.min(betweenness_values)
    
    stats_text = f'Mean Betweenness: {mean_betweenness:.4f}\nMedian Betweenness: {median_betweenness:.4f}\nMax Betweenness: {max_betweenness:.4f}\nMin Betweenness: {min_betweenness:.4f}\nTotal Nodes: {len(betweenness_values)}'
    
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
    
    print("Building NetworkX graph...")
    G = build_networkx_graph(edges)
    print(f"Graph has {G.number_of_nodes()} nodes and {G.number_of_edges()} edges")
    
    print("Calculating betweenness centrality...")
    betweenness_centrality = calculate_betweenness_centrality(G)
    
    betweenness_values = list(betweenness_centrality.values())
    print(f"Average betweenness centrality: {np.mean(betweenness_values):.4f}")
    print(f"Median betweenness centrality: {np.median(betweenness_values):.4f}")
    print(f"Max betweenness centrality: {max(betweenness_values):.4f}")
    print(f"Min betweenness centrality: {min(betweenness_values):.4f}")
    
    print("Creating betweenness centrality distribution histogram...")
    plt = create_betweenness_distribution_histogram(betweenness_centrality)
    
    output_file = 'friendship_network_betweenness_centrality_distribution.png'
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    print(f"Betweenness centrality distribution histogram saved as: {output_file}")
    
    plt.show()
    
    print("\nBetweenness Centrality Summary:")
    print("Node ID\tBetweenness Centrality")
    print("-" * 40)
    for node, betweenness in sorted(betweenness_centrality.items(), key=lambda x: x[1], reverse=True)[:10]:
        print(f"{node}\t{betweenness:.4f}")
    
    if len(betweenness_centrality) > 10:
        print(f"... and {len(betweenness_centrality) - 10} more nodes")

if __name__ == "__main__":
    main()
