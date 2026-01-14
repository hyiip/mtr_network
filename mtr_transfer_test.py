"""
MTR Network Transfer Analysis
Tests the claim: Any two MTR stations can be reached with <=2 transfers (excluding Disneyland)
"""

import networkx as nx
from collections import defaultdict
from itertools import combinations

# Chinese station names mapping
chinese_names = {
    # Island Line
    "Kennedy Town": "堅尼地城",
    "HKU": "香港大學",
    "Sai Ying Pun": "西營盤",
    "Sheung Wan": "上環",
    "Central": "中環",
    "Admiralty": "金鐘",
    "Wan Chai": "灣仔",
    "Causeway Bay": "銅鑼灣",
    "Tin Hau": "天后",
    "Fortress Hill": "炮台山",
    "North Point": "北角",
    "Quarry Bay": "鰂魚涌",
    "Tai Koo": "太古",
    "Sai Wan Ho": "西灣河",
    "Shau Kei Wan": "筲箕灣",
    "Heng Fa Chuen": "杏花邨",
    "Chai Wan": "柴灣",
    # Tsuen Wan Line
    "Tsuen Wan": "荃灣",
    "Tai Wo Hau": "大窩口",
    "Kwai Hing": "葵興",
    "Kwai Fong": "葵芳",
    "Lai King": "荔景",
    "Mei Foo": "美孚",
    "Lai Chi Kok": "荔枝角",
    "Cheung Sha Wan": "長沙灣",
    "Sham Shui Po": "深水埗",
    "Prince Edward": "太子",
    "Mong Kok": "旺角",
    "Yau Ma Tei": "油麻地",
    "Jordan": "佐敦",
    "Tsim Sha Tsui": "尖沙咀",
    # Kwun Tong Line
    "Whampoa": "黃埔",
    "Ho Man Tin": "何文田",
    "Shek Kip Mei": "石硤尾",
    "Kowloon Tong": "九龍塘",
    "Lok Fu": "樂富",
    "Wong Tai Sin": "黃大仙",
    "Diamond Hill": "鑽石山",
    "Choi Hung": "彩虹",
    "Kowloon Bay": "九龍灣",
    "Ngau Tau Kok": "牛頭角",
    "Kwun Tong": "觀塘",
    "Lam Tin": "藍田",
    "Yau Tong": "油塘",
    "Tiu Keng Leng": "調景嶺",
    # Tseung Kwan O Line
    "Tseung Kwan O": "將軍澳",
    "Hang Hau": "坑口",
    "Po Lam": "寶琳",
    "LOHAS Park": "康城",
    # South Island Line
    "Ocean Park": "海洋公園",
    "Wong Chuk Hang": "黃竹坑",
    "Lei Tung": "利東",
    "South Horizons": "海怡半島",
    # Tung Chung Line
    "Hong Kong": "香港",
    "Kowloon": "九龍",
    "Olympic": "奧運",
    "Nam Cheong": "南昌",
    "Tsing Yi": "青衣",
    "Sunny Bay": "欣澳",
    "Tung Chung": "東涌",
    # Airport Express
    "Airport": "機場",
    "AsiaWorld-Expo": "博覽館",
    # Disneyland Resort Line
    "Disneyland Resort": "迪士尼",
    # East Rail Line
    "Exhibition Centre": "會展",
    "Hung Hom": "紅磡",
    "Mong Kok East": "旺角東",
    "Tai Wai": "大圍",
    "Sha Tin": "沙田",
    "Fo Tan": "火炭",
    "Racecourse": "馬場",
    "University": "大學",
    "Tai Po Market": "大埔墟",
    "Tai Wo": "太和",
    "Fanling": "粉嶺",
    "Sheung Shui": "上水",
    "Lo Wu": "羅湖",
    "Lok Ma Chau": "落馬洲",
    # Tuen Ma Line
    "Tuen Mun": "屯門",
    "Siu Hong": "兆康",
    "Tin Shui Wai": "天水圍",
    "Long Ping": "朗屏",
    "Yuen Long": "元朗",
    "Kam Sheung Road": "錦上路",
    "Tsuen Wan West": "荃灣西",
    "Austin": "柯士甸",
    "East Tsim Sha Tsui": "尖東",
    "To Kwa Wan": "土瓜灣",
    "Sung Wong Toi": "宋皇臺",
    "Kai Tak": "啟德",
    "Hin Keng": "顯徑",
    "Che Kung Temple": "車公廟",
    "Sha Tin Wai": "沙田圍",
    "City One": "第一城",
    "Shek Mun": "石門",
    "Tai Shui Hang": "大水坑",
    "Heng On": "恒安",
    "Ma On Shan": "馬鞍山",
    "Wu Kai Sha": "烏溪沙",
}

# Define MTR lines and their stations
lines = {
    "Island": [
        "Kennedy Town",
        "HKU",
        "Sai Ying Pun",
        "Sheung Wan",
        "Central",
        "Admiralty",
        "Wan Chai",
        "Causeway Bay",
        "Tin Hau",
        "Fortress Hill",
        "North Point",
        "Quarry Bay",
        "Tai Koo",
        "Sai Wan Ho",
        "Shau Kei Wan",
        "Heng Fa Chuen",
        "Chai Wan",
    ],
    "Tsuen Wan": [
        "Tsuen Wan",
        "Tai Wo Hau",
        "Kwai Hing",
        "Kwai Fong",
        "Lai King",
        "Mei Foo",
        "Lai Chi Kok",
        "Cheung Sha Wan",
        "Sham Shui Po",
        "Prince Edward",
        "Mong Kok",
        "Yau Ma Tei",
        "Jordan",
        "Tsim Sha Tsui",
        "Admiralty",
        "Central",
    ],
    "Kwun Tong": [
        "Whampoa",
        "Ho Man Tin",
        "Yau Ma Tei",
        "Mong Kok",
        "Prince Edward",
        "Shek Kip Mei",
        "Kowloon Tong",
        "Lok Fu",
        "Wong Tai Sin",
        "Diamond Hill",
        "Choi Hung",
        "Kowloon Bay",
        "Ngau Tau Kok",
        "Kwun Tong",
        "Lam Tin",
        "Yau Tong",
        "Tiu Keng Leng",
    ],
    "Tseung Kwan O": [
        "North Point",
        "Quarry Bay",
        "Yau Tong",
        "Tiu Keng Leng",
        "Tseung Kwan O",
        "Hang Hau",
        "Po Lam",
    ],
    "South Island": [
        "Admiralty",
        "Ocean Park",
        "Wong Chuk Hang",
        "Lei Tung",
        "South Horizons",
    ],
    "Tung Chung": [
        "Hong Kong",
        "Kowloon",
        "Olympic",
        "Nam Cheong",
        "Lai King",
        "Tsing Yi",
        "Sunny Bay",
        "Tung Chung",
    ],
    "Airport Express": [
        "Hong Kong",
        "Kowloon",
        "Tsing Yi",
        "Airport",
        "AsiaWorld-Expo",
    ],
    "Disneyland Resort": ["Sunny Bay", "Disneyland Resort"],
    "East Rail": [
        "Admiralty",
        "Exhibition Centre",
        "Hung Hom",
        "Mong Kok East",
        "Kowloon Tong",
        "Tai Wai",
        "Sha Tin",
        "Fo Tan",
        "Racecourse",
        "University",
        "Tai Po Market",
        "Tai Wo",
        "Fanling",
        "Sheung Shui",
        "Lo Wu",
    ],
    "Tuen Ma": [
        "Tuen Mun",
        "Siu Hong",
        "Tin Shui Wai",
        "Long Ping",
        "Yuen Long",
        "Kam Sheung Road",
        "Tsuen Wan West",
        "Mei Foo",
        "Nam Cheong",
        "Austin",
        "East Tsim Sha Tsui",
        "Hung Hom",
        "Ho Man Tin",
        "To Kwa Wan",
        "Sung Wong Toi",
        "Kai Tak",
        "Diamond Hill",
        "Hin Keng",
        "Tai Wai",
        "Che Kung Temple",
        "Sha Tin Wai",
        "City One",
        "Shek Mun",
        "Tai Shui Hang",
        "Heng On",
        "Ma On Shan",
        "Wu Kai Sha",
    ],
}

# Walkway connections
interchange_walkways = [
    ("Central", "Hong Kong"),
    ("Tsim Sha Tsui", "East Tsim Sha Tsui"),
]

# Branch connections (same line, no transfer needed)
# Format: (station1, station2, line_name)
branch_edges = [
    ("Sheung Shui", "Lok Ma Chau", "East Rail"),  # East Rail branch to Lok Ma Chau
    ("Tseung Kwan O", "LOHAS Park", "Tseung Kwan O"),  # TKO branch to LOHAS Park
]


def get_chinese(station):
    """Get Chinese name for a station."""
    return chinese_names.get(station, station)


def build_mtr_graph():
    """Build graph where nodes are (station, line) tuples."""
    G = nx.Graph()
    station_lines = defaultdict(set)

    for line_name, stations in lines.items():
        for station in stations:
            station_lines[station].add(line_name)
            G.add_node((station, line_name))

        for i in range(len(stations) - 1):
            G.add_edge(
                (stations[i], line_name),
                (stations[i + 1], line_name),
                weight=0,
                edge_type="same_line",
            )

    # Add branch edges (same line, no transfer)
    for junction, branch_station, line_name in branch_edges:
        station_lines[branch_station].add(line_name)
        G.add_node((branch_station, line_name))
        G.add_edge(
            (junction, line_name),
            (branch_station, line_name),
            weight=0,
            edge_type="same_line",
        )

    for station, serving_lines in station_lines.items():
        for line1, line2 in combinations(serving_lines, 2):
            G.add_edge(
                (station, line1), (station, line2), weight=1, edge_type="transfer"
            )

    for station1, station2 in interchange_walkways:
        lines1 = station_lines[station1]
        lines2 = station_lines[station2]
        for line1 in lines1:
            for line2 in lines2:
                G.add_edge(
                    (station1, line1), (station2, line2), weight=1, edge_type="walkway"
                )

    return G, station_lines


def min_transfers(G, station_lines, start_station, end_station):
    """Find minimum transfers between two stations."""
    if start_station == end_station:
        return 0, [(start_station, None)]

    start_nodes = [(start_station, line) for line in station_lines[start_station]]
    end_nodes = set((end_station, line) for line in station_lines[end_station])

    if not start_nodes or not end_nodes:
        return float("inf"), []

    min_cost = float("inf")
    best_path = []

    for start_node in start_nodes:
        for end_node in end_nodes:
            try:
                path = nx.dijkstra_path(G, start_node, end_node, weight="weight")
                cost = nx.dijkstra_path_length(G, start_node, end_node, weight="weight")
                if cost < min_cost:
                    min_cost = cost
                    best_path = path
            except nx.NetworkXNoPath:
                continue

    return min_cost, best_path


def extract_interchanges(path):
    """Extract interchange stations from a path."""
    if not path or len(path) < 2:
        return []

    interchanges = []
    current_line = path[0][1]

    for i, (station, line) in enumerate(path[1:], 1):
        if line != current_line:
            # Transfer happened - the station where we transfer is an interchange
            # It could be same station (normal transfer) or different station (walkway)
            prev_station = path[i - 1][0]
            if prev_station == station:
                interchanges.append(station)
            else:
                # Walkway transfer - show both stations
                interchanges.append(f"{prev_station}/{station}")
            current_line = line

    return interchanges


def format_route_chinese(start, end, path):
    """Format route as: start -> [interchanges] -> end in Chinese."""
    interchanges = extract_interchanges(path)

    start_cn = get_chinese(start)
    end_cn = get_chinese(end)

    if interchanges:
        interchange_str = ", ".join(
            [
                get_chinese(ic)
                if "/" not in ic
                else "/".join(get_chinese(s) for s in ic.split("/"))
                for ic in interchanges
            ]
        )
        return f"{start_cn} -> [{interchange_str}] -> {end_cn}"
    else:
        return f"{start_cn} -> {end_cn}"


def analyze_network(exclude_disneyland=True):
    """Analyze the MTR network."""
    G, station_lines = build_mtr_graph()
    all_stations = set(station_lines.keys())

    if exclude_disneyland:
        all_stations.discard("Disneyland Resort")

    print(f"Total stations: {len(all_stations)}")
    print(f"Total station-line nodes: {G.number_of_nodes()}")
    print(f"Total edges: {G.number_of_edges()}")
    print()

    max_transfers = 0
    worst_pairs = []
    transfer_distribution = defaultdict(int)

    station_list = sorted(all_stations)
    total_pairs = len(station_list) * (len(station_list) - 1) // 2

    print(f"Analyzing {total_pairs} station pairs...")

    for i, station1 in enumerate(station_list):
        for station2 in station_list[i + 1 :]:
            transfers, path = min_transfers(G, station_lines, station1, station2)
            transfer_distribution[transfers] += 1

            if transfers > max_transfers:
                max_transfers = transfers
                worst_pairs = [(station1, station2, transfers, path)]
            elif transfers == max_transfers:
                worst_pairs.append((station1, station2, transfers, path))

    print("\n" + "=" * 70)
    print("RESULTS")
    print("=" * 70)

    print("\nTransfer Distribution:")
    for t in sorted(transfer_distribution.keys()):
        pct = 100 * transfer_distribution[t] / total_pairs
        print(f"  {t} transfer(s): {transfer_distribution[t]} pairs ({pct:.1f}%)")

    print(f"\nMaximum transfers needed: {max_transfers}")

    if max_transfers > 2:
        print(
            f"\n[!] CLAIM IS FALSE! Found {len(worst_pairs)} pairs requiring {max_transfers} transfers:\n"
        )
        for idx, (s1, s2, t, path) in enumerate(worst_pairs, 1):
            route = format_route_chinese(s1, s2, path)
            print(f"  {idx:2d}. {route}")
    else:
        print(
            "\n[OK] CLAIM IS TRUE! All station pairs can be reached with <=2 transfers."
        )

    return transfer_distribution, worst_pairs


def test_from_station(source, targets=None):
    """Test transfers from a source station to specific targets or a line."""
    G, station_lines = build_mtr_graph()

    if targets is None:
        targets = sorted(station_lines.keys())

    print(f"\nTransfers from {get_chinese(source)} ({source}):")
    print("-" * 70)

    for dest in targets:
        if dest == source:
            continue
        transfers, path = min_transfers(G, station_lines, source, dest)
        route = format_route_chinese(source, dest, path)
        print(f"  {transfers} transfers: {route}")

        # Show detailed path
        if path:
            path_detail = []
            for station, line in path:
                path_detail.append(f"{get_chinese(station)}[{line}]")
            print(f"      Path: {' -> '.join(path_detail)}")
        print()


if __name__ == "__main__":
    print("MTR Network Transfer Analysis")
    print("=" * 70)
    print("Testing claim: Any two stations reachable with <=2 transfers")
    print("(Excluding Disneyland Resort)")
    print("=" * 70 + "\n")

    analyze_network(exclude_disneyland=True)

    print("MTR Network Transfer Analysis")
    print("=" * 70)
    print("Testing claim: Any two stations reachable with <=2 transfers")
    print("(Including Disneyland Resort)")
    print("=" * 70 + "\n")

    analyze_network(exclude_disneyland=False)

    # # Test Airport to Kwun Tong Line stations
    # kwun_tong_line = [
    #     "Whampoa", "Ho Man Tin", "Yau Ma Tei", "Mong Kok", "Prince Edward",
    #     "Shek Kip Mei", "Kowloon Tong", "Lok Fu", "Wong Tai Sin", "Diamond Hill",
    #     "Choi Hung", "Kowloon Bay", "Ngau Tau Kok", "Kwun Tong", "Lam Tin",
    #     "Yau Tong", "Tiu Keng Leng"
    # ]

    # print("\n" + "="*70)
    # print("DEBUG: Airport to Kwun Tong Line stations")
    # print("="*70)
    # test_from_station("Airport", kwun_tong_line)
