"""
MTR Network Transfer Analysis
Tests the claim: Any two MTR stations can be reached with <=2 transfers (excluding Disneyland)
"""

import networkx as nx
from collections import defaultdict
from itertools import combinations
import heapq

# Define MTR lines and their stations (based on 2024 map)
# Each line is a list of stations in order

lines = {
    "Island": [
        "Kennedy Town", "HKU", "Sai Ying Pun", "Sheung Wan", "Central",
        "Admiralty", "Wan Chai", "Causeway Bay", "Tin Hau", "Fortress Hill",
        "North Point", "Quarry Bay", "Tai Koo", "Sai Wan Ho", "Shau Kei Wan",
        "Heng Fa Chuen", "Chai Wan"
    ],

    "Tsuen Wan": [
        "Tsuen Wan", "Tai Wo Hau", "Kwai Hing", "Kwai Fong", "Lai King",
        "Mei Foo", "Lai Chi Kok", "Cheung Sha Wan", "Sham Shui Po",
        "Prince Edward", "Mong Kok", "Yau Ma Tei", "Jordan", "Tsim Sha Tsui",
        "Admiralty", "Central"
    ],

    "Kwun Tong": [
        "Whampoa", "Ho Man Tin", "Yau Ma Tei", "Mong Kok", "Prince Edward",
        "Shek Kip Mei", "Kowloon Tong", "Lok Fu", "Wong Tai Sin", "Diamond Hill",
        "Choi Hung", "Kowloon Bay", "Ngau Tau Kok", "Kwun Tong", "Lam Tin",
        "Yau Tong", "Tiu Keng Leng"
    ],

    "Tseung Kwan O": [
        "North Point", "Quarry Bay", "Yau Tong", "Tiu Keng Leng",
        "Tseung Kwan O", "Hang Hau", "Po Lam"
    ],

    "Tseung Kwan O_LOHAS": [  # Branch to LOHAS Park
        "Tiu Keng Leng", "Tseung Kwan O", "LOHAS Park"
    ],

    "South Island": [
        "Admiralty", "Ocean Park", "Wong Chuk Hang", "Lei Tung", "South Horizons"
    ],

    "Tung Chung": [
        "Hong Kong", "Kowloon", "Olympic", "Nam Cheong", "Lai King",
        "Tsing Yi", "Sunny Bay", "Tung Chung"
    ],

    "Airport Express": [
        "Hong Kong", "Kowloon", "Tsing Yi", "Airport", "AsiaWorld-Expo"
    ],

    "Disneyland Resort": [
        "Sunny Bay", "Disneyland Resort"
    ],

    "East Rail": [
        "Admiralty", "Exhibition Centre", "Hung Hom", "Mong Kok East",
        "Kowloon Tong", "Tai Wai", "Sha Tin", "Fo Tan", "Racecourse",
        "University", "Tai Po Market", "Tai Wo", "Fanling", "Sheung Shui",
        "Lo Wu"
    ],

    "East Rail_LMC": [  # Branch to Lok Ma Chau
        "Sheung Shui", "Lok Ma Chau"
    ],

    "Tuen Ma": [
        "Tuen Mun", "Siu Hong", "Tin Shui Wai", "Long Ping", "Yuen Long",
        "Kam Sheung Road", "Tsuen Wan West", "Mei Foo", "Nam Cheong",
        "Austin", "East Tsim Sha Tsui", "Hung Hom", "Ho Man Tin",
        "To Kwa Wan", "Sung Wong Toi", "Kai Tak", "Diamond Hill",
        "Hin Keng", "Tai Wai", "Che Kung Temple", "Sha Tin Wai", "City One",
        "Shek Mun", "Tai Shui Hang", "Heng On", "Ma On Shan", "Wu Kai Sha"
    ],
}

# Note: Central and Hong Kong are connected via walkway (treated as interchange)
# Tsim Sha Tsui and East Tsim Sha Tsui are connected via walkway
interchange_walkways = [
    ("Central", "Hong Kong"),
    ("Tsim Sha Tsui", "East Tsim Sha Tsui"),
]


def build_mtr_graph():
    """
    Build a graph where:
    - Nodes are (station, line) tuples
    - Edges connect:
      1. Adjacent stations on the same line (weight=0, no transfer)
      2. Same station on different lines (weight=1, transfer)
    """
    G = nx.Graph()

    # Track which lines serve each station
    station_lines = defaultdict(set)

    # Add edges for each line
    for line_name, stations in lines.items():
        for station in stations:
            station_lines[station].add(line_name)
            G.add_node((station, line_name))

        # Connect adjacent stations on the same line (no transfer needed)
        for i in range(len(stations) - 1):
            G.add_edge(
                (stations[i], line_name),
                (stations[i+1], line_name),
                weight=0,
                edge_type="same_line"
            )

    # Add transfer edges (same station, different lines)
    for station, serving_lines in station_lines.items():
        for line1, line2 in combinations(serving_lines, 2):
            G.add_edge(
                (station, line1),
                (station, line2),
                weight=1,
                edge_type="transfer"
            )

    # Add walkway connections (treated as transfers)
    for station1, station2 in interchange_walkways:
        lines1 = station_lines[station1]
        lines2 = station_lines[station2]
        for line1 in lines1:
            for line2 in lines2:
                G.add_edge(
                    (station1, line1),
                    (station2, line2),
                    weight=1,
                    edge_type="walkway"
                )

    return G, station_lines


def min_transfers(G, station_lines, start_station, end_station):
    """
    Find minimum number of transfers needed between two stations.
    Uses Dijkstra's algorithm on the (station, line) graph.
    """
    if start_station == end_station:
        return 0, [start_station]

    # Get all possible starting and ending nodes
    start_nodes = [(start_station, line) for line in station_lines[start_station]]
    end_nodes = set((end_station, line) for line in station_lines[end_station])

    if not start_nodes or not end_nodes:
        return float('inf'), []

    # Dijkstra from all start nodes
    min_cost = float('inf')
    best_path = []

    for start_node in start_nodes:
        try:
            # Find shortest path (by transfer count) to any end node
            for end_node in end_nodes:
                try:
                    path = nx.dijkstra_path(G, start_node, end_node, weight='weight')
                    cost = nx.dijkstra_path_length(G, start_node, end_node, weight='weight')
                    if cost < min_cost:
                        min_cost = cost
                        best_path = path
                except nx.NetworkXNoPath:
                    continue
        except:
            continue

    return min_cost, best_path


def analyze_network(exclude_disneyland=True):
    """
    Analyze the MTR network and find all station pairs that require more than 2 transfers.
    """
    G, station_lines = build_mtr_graph()

    # Get all unique stations
    all_stations = set(station_lines.keys())

    if exclude_disneyland:
        all_stations.discard("Disneyland Resort")

    print(f"Total stations (excluding Disneyland: {exclude_disneyland}): {len(all_stations)}")
    print(f"Total station-line nodes: {G.number_of_nodes()}")
    print(f"Total edges: {G.number_of_edges()}")
    print()

    # Analyze all pairs
    max_transfers = 0
    worst_pairs = []
    transfer_distribution = defaultdict(int)

    station_list = sorted(all_stations)
    total_pairs = len(station_list) * (len(station_list) - 1) // 2

    print(f"Analyzing {total_pairs} station pairs...")

    for i, station1 in enumerate(station_list):
        for station2 in station_list[i+1:]:
            transfers, path = min_transfers(G, station_lines, station1, station2)
            transfer_distribution[transfers] += 1

            if transfers > max_transfers:
                max_transfers = transfers
                worst_pairs = [(station1, station2, transfers, path)]
            elif transfers == max_transfers:
                worst_pairs.append((station1, station2, transfers, path))

    # Print results
    print("\n" + "="*60)
    print("RESULTS")
    print("="*60)

    print("\nTransfer Distribution:")
    for t in sorted(transfer_distribution.keys()):
        pct = 100 * transfer_distribution[t] / total_pairs
        print(f"  {t} transfer(s): {transfer_distribution[t]} pairs ({pct:.1f}%)")

    print(f"\nMaximum transfers needed: {max_transfers}")

    if max_transfers > 2:
        print(f"\n[!] CLAIM IS FALSE! Found {len(worst_pairs)} pairs requiring >{2} transfers:")
        for s1, s2, t, path in worst_pairs[:10]:  # Show first 10
            print(f"\n  {s1} -> {s2}: {t} transfers")
            print(f"    Path: {format_path(path)}")
    else:
        print(f"\n[OK] CLAIM IS TRUE! All station pairs can be reached with <=2 transfers.")

    # Find pairs with exactly 2 transfers (edge cases)
    two_transfer_pairs = [(s1, s2, t, p) for s1, s2, t, p in
                          [(station1, station2, *min_transfers(G, station_lines, station1, station2))
                           for station1, station2 in combinations(station_list, 2)]
                          if t == 2]

    print(f"\nPairs requiring exactly 2 transfers: {len(two_transfer_pairs)}")
    if two_transfer_pairs:
        print("Examples:")
        for s1, s2, t, path in two_transfer_pairs[:5]:
            print(f"  {s1} -> {s2}")
            print(f"    Path: {format_path(path)}")

    return transfer_distribution, worst_pairs


def format_path(path):
    """Format a path for display, showing transfers."""
    if not path:
        return "No path"

    result = []
    current_line = path[0][1]
    result.append(f"[{current_line}] {path[0][0]}")

    for station, line in path[1:]:
        if line != current_line:
            result.append(f"-> TRANSFER to [{line}]")
            current_line = line
        result.append(f"-> {station}")

    return " ".join(result)


def test_specific_pair(station1, station2):
    """Test a specific station pair."""
    G, station_lines = build_mtr_graph()
    transfers, path = min_transfers(G, station_lines, station1, station2)
    print(f"\n{station1} -> {station2}")
    print(f"Minimum transfers: {transfers}")
    print(f"Path: {format_path(path)}")
    return transfers, path


if __name__ == "__main__":
    print("MTR Network Transfer Analysis")
    print("="*60)
    print("Testing claim: Any two stations reachable with <=2 transfers")
    print("(Excluding Disneyland Resort)")
    print("="*60 + "\n")

    # Run full analysis
    analyze_network(exclude_disneyland=True)

    # Test some interesting pairs
    print("\n" + "="*60)
    print("TESTING SPECIFIC PAIRS")
    print("="*60)

    test_cases = [
        ("Chai Wan", "Tuen Mun"),  # Far east to far west
        ("Lo Wu", "South Horizons"),  # Border to south island
        ("Airport", "LOHAS Park"),  # Two termini
        ("Wu Kai Sha", "Kennedy Town"),  # Northeast to west
        ("Po Lam", "Tung Chung"),  # East to Lantau
    ]

    for s1, s2 in test_cases:
        test_specific_pair(s1, s2)
