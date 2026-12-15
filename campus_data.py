"""Adapt the campus GeoPackage into the app's routing and map data."""

from pathlib import Path

from data_structures.data_loader import (
    load_campus_data,
    prepare_graph_data,
    print_data_summary,
)

ROOT = Path(__file__).resolve().parent
GPKG = ROOT / "assets" / "zust_campus.gpkg"

nodes_gdf, paths_gdf = load_campus_data(nodes_path=GPKG, paths_path=GPKG)
usable_nodes = nodes_gdf[
    nodes_gdf.geometry.notna() & ~nodes_gdf.geometry.is_empty
].copy()
graph_nodes, graph_edges = prepare_graph_data(usable_nodes, paths_gdf)

NODES = {}
for node_id, attributes in graph_nodes.items():
    name = attributes.get("name_en")
    if name is None or str(name).strip() == "":
        name = attributes.get("name_zh")
    name = str(name) if name is not None else node_id

    NODES[node_id] = {
        "name": name,
        "short": name.upper(),
        "type": str(attributes["node_type"]),
        "x": attributes["x"],
        "y": attributes["y"],
    }

EDGES = [
    (edge["from_node"], edge["to_node"], edge["distance_m"])
    for edge in graph_edges
]

walkable_edge_ids = {edge["edge_id"] for edge in graph_edges}
PATH_GEOMETRIES = {}
for _, row in paths_gdf.iterrows():
    if str(row["edge_id"]) in walkable_edge_ids:
        PATH_GEOMETRIES[(row["from_node"], row["to_node"])] = row.geometry

DESTINATIONS = {
    node_id: data
    for node_id, data in NODES.items()
    if "junction" not in data["type"].lower()
}

print_data_summary(nodes_gdf, paths_gdf, graph_nodes, graph_edges)
