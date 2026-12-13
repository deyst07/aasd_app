from collections import Counter, defaultdict
from itertools import combinations

import networkx as nx

MAX_CATEGORY_APPS = 30
MAX_DEVELOPER_APPS = 20
MAX_VISUAL_NODES = 300


def build_app_graph(rows):
    graph = nx.Graph()
    category_groups = defaultdict(list)
    developer_groups = defaultdict(list)

    for row in rows:
        data = row._mapping if hasattr(row, "_mapping") else row
        app_id = data["app_id"]
        app_name = data["app_name"] or "Без названия"
        category = (data["category"] or "").strip()
        developer = (data["developer_id"] or "").strip()

        if not app_id or (not category and not developer):
            continue

        graph.add_node(
            str(app_id),
            app_name=str(app_name),
            category=category or "Не указана",
            developer=developer or "Не указан",
        )

        if category:
            category_groups[category].append(str(app_id))
        if developer:
            developer_groups[developer].append(str(app_id))

    def connect_groups(groups, max_size, weight):
        for app_ids in groups.values():
            selected = sorted(set(app_ids))[:max_size]
            for first, second in combinations(selected, 2):
                if graph.has_edge(first, second):
                    graph[first][second]["weight"] += weight
                else:
                    graph.add_edge(first, second, weight=weight)

    connect_groups(category_groups, MAX_CATEGORY_APPS, 1)
    connect_groups(developer_groups, MAX_DEVELOPER_APPS, 2)
    return graph


def analyze_app_communities(rows):
    graph = build_app_graph(rows)

    if graph.number_of_nodes() == 0:
        return {
            "error": "Недостаточно приложений с заполненной категорией или разработчиком.",
            "node_count": 0,
            "edge_count": 0,
            "community_count": 0,
            "communities": [],
            "graph_nodes": [],
            "graph_edges": [],
        }

    if graph.number_of_edges() == 0:
        groups = [{node} for node in graph.nodes]
    else:
        groups = nx.community.louvain_communities(
            graph,
            weight="weight",
            resolution=1,
            seed=42,
        )

    groups = sorted(groups, key=lambda group: (-len(group), min(group)))
    community_by_node = {}
    communities = []

    for community_id, members in enumerate(groups, start=1):
        app_rows = []
        categories = Counter()
        developers = set()

        for node in members:
            attrs = graph.nodes[node]
            categories[attrs["category"]] += 1
            if attrs["developer"] != "Не указан":
                developers.add(attrs["developer"])
            app_rows.append({
                "app_id": node,
                "app_name": attrs["app_name"],
                "category": attrs["category"],
                "developer": attrs["developer"],
            })
            community_by_node[node] = community_id

        app_rows.sort(key=lambda app: (app["app_name"].casefold(), app["app_id"]))
        communities.append({
            "id": community_id,
            "size": len(members),
            "developers_count": len(developers),
            "categories": [
                {"name": name, "count": count}
                for name, count in categories.most_common(5)
            ],
            "apps": app_rows[:10],
        })

    important_nodes = sorted(
        graph.nodes,
        key=lambda node: (-graph.degree(node, weight="weight"), node),
    )[:MAX_VISUAL_NODES]
    visible = set(important_nodes)
    graph_nodes = [
        {
            "id": node,
            "label": graph.nodes[node]["app_name"][:28],
            "title": (
                f"{graph.nodes[node]['app_name']}<br>"
                f"Категория: {graph.nodes[node]['category']}<br>"
                f"Разработчик: {graph.nodes[node]['developer']}"
            ),
            "group": community_by_node[node],
            "url": "/apps/" + node,
        }
        for node in important_nodes
    ]
    graph_edges = [
        {"from": first, "to": second, "value": attrs["weight"]}
        for first, second, attrs in graph.edges(data=True)
        if first in visible and second in visible
    ]

    return {
        "node_count": graph.number_of_nodes(),
        "edge_count": graph.number_of_edges(),
        "community_count": len(communities),
        "communities": communities,
        "graph_nodes": graph_nodes,
        "graph_edges": graph_edges,
        "visual_node_count": len(graph_nodes),
    }
