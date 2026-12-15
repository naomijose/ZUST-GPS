"""
data_loader.py
Loads the ZUST GPS campus GeoPackages and prepares data for graph algorithms.
The loader keeps the original GeoPackage records unchanged. Nodes with empty
point geometries are retained in the loaded GeoDataFrame but excluded from
the graph-ready node dictionary, because they have no usable map coordinates.
"""

from pathlib import Path
import math

import geopandas as gpd
import pandas as pd


BASE_DIR = Path(__file__).resolve().parent
DEFAULT_NODES_PATH = BASE_DIR / "data" / "campus_nodes.gpkg"
DEFAULT_PATHS_PATH = BASE_DIR / "data" / "campus_paths.gpkg"

NODES_LAYER = "campus_nodes"
PATHS_LAYER = "campus_paths"
EXPECTED_EPSG = 32651

REQUIRED_NODE_FIELDS = {"node_id"}
REQUIRED_PATH_FIELDS = {
    "edge_id",
    "from_node",
    "to_node",
    "distance_m",
    "walkable",
}


class CampusDataError(Exception):
    """Raised when the campus GIS data cannot safely be used."""


def _read_layer(file_path, layer_name):
    """Read one GeoPackage layer and provide a helpful error if it fails."""
    file_path = Path(file_path)

    if not file_path.exists():
        raise CampusDataError(
            f"File not found: {file_path}\n"
            "Check that both GeoPackages are inside the project's data folder."
        )

    try:
        available_layers = set(gpd.list_layers(file_path)["name"].tolist())
        if layer_name not in available_layers:
            raise CampusDataError(
                f"Layer '{layer_name}' was not found in {file_path.name}. "
                f"Available layers: {sorted(available_layers)}"
            )
        return gpd.read_file(file_path, layer=layer_name)
    except CampusDataError:
        raise
    except Exception as exc:
        raise CampusDataError(
            f"Could not read layer '{layer_name}' from {file_path.name}: {exc}"
        ) from exc


def load_campus_data(
    nodes_path=DEFAULT_NODES_PATH,
    paths_path=DEFAULT_PATHS_PATH,
    nodes_layer=NODES_LAYER,
    paths_layer=PATHS_LAYER,
    expected_epsg=EXPECTED_EPSG,
):
    """
    Load and validate the campus node and path layers.

    Returns:
        nodes (GeoDataFrame): All node records, including empty geometries.
        paths (GeoDataFrame): All path records.

    Empty node geometries are deliberately not deleted or modified here.
    They are reported and later excluded from graph-ready coordinates.
    """
    nodes = _read_layer(nodes_path, nodes_layer)
    paths = _read_layer(paths_path, paths_layer)

    if nodes.empty:
        raise CampusDataError("The campus_nodes layer contains no records.")
    if paths.empty:
        raise CampusDataError("The campus_paths layer contains no records.")

    missing_node_fields = REQUIRED_NODE_FIELDS - set(nodes.columns)
    missing_path_fields = REQUIRED_PATH_FIELDS - set(paths.columns)

    if missing_node_fields:
        raise CampusDataError(
            f"campus_nodes is missing required fields: "
            f"{sorted(missing_node_fields)}"
        )
    if missing_path_fields:
        raise CampusDataError(
            f"campus_paths is missing required fields: "
            f"{sorted(missing_path_fields)}"
        )

    if nodes.crs is None or paths.crs is None:
        raise CampusDataError("One or both layers have no CRS defined.")

    if nodes.crs != paths.crs:
        raise CampusDataError(
            f"CRS mismatch: nodes use {nodes.crs}, paths use {paths.crs}."
        )

    if expected_epsg is not None:
        actual_epsg = nodes.crs.to_epsg()
        if actual_epsg != expected_epsg:
            raise CampusDataError(
                f"Expected EPSG:{expected_epsg}, but the files use "
                f"{nodes.crs} (EPSG:{actual_epsg})."
            )

    if not nodes.crs.is_projected:
        raise CampusDataError(
            "The campus layers must use a projected CRS so distances "
            "and coordinates are measured in map units."
        )

    # IDs are normalized to strings for consistent graph dictionary keys.
    for frame, field, label in (
        (nodes, "node_id", "node"),
        (paths, "edge_id", "edge"),
        (paths, "from_node", "from_node"),
        (paths, "to_node", "to_node"),
    ):
        values = frame[field]
        if values.isna().any() or values.astype(str).str.strip().eq("").any():
            raise CampusDataError(f"Some {label} IDs are missing or blank.")
        frame[field] = values.astype(str).str.strip()

    if nodes["node_id"].duplicated().any():
        duplicates = nodes.loc[
            nodes["node_id"].duplicated(keep=False), "node_id"
        ].tolist()
        raise CampusDataError(f"Duplicate node IDs found: {duplicates}")

    if paths["edge_id"].duplicated().any():
        duplicates = paths.loc[
            paths["edge_id"].duplicated(keep=False), "edge_id"
        ].tolist()
        raise CampusDataError(f"Duplicate edge IDs found: {duplicates}")

    # Empty node geometries are allowed, but non-empty geometries must be points.
    nonempty_node_geometry = nodes.geometry.notna() & ~nodes.geometry.is_empty
    wrong_node_types = nodes.loc[
        nonempty_node_geometry & (nodes.geometry.geom_type != "Point")
    ]
    if not wrong_node_types.empty:
        raise CampusDataError("campus_nodes contains geometry other than points.")

    if paths.geometry.isna().any() or paths.geometry.is_empty.any():
        raise CampusDataError("Some campus paths have empty geometries.")

    if not paths.geometry.geom_type.eq("LineString").all():
        raise CampusDataError("campus_paths must contain LineString geometries.")

    # Check that all path endpoints refer to a node record.
    known_node_ids = set(nodes["node_id"])
    referenced_node_ids = set(paths["from_node"]) | set(paths["to_node"])
    unknown_ids = referenced_node_ids - known_node_ids
    if unknown_ids:
        raise CampusDataError(
            f"Paths refer to node IDs that do not exist: {sorted(unknown_ids)}"
        )

    # A path must not refer to a node whose point geometry is empty.
    usable_node_ids = set(nodes.loc[nonempty_node_geometry, "node_id"])
    endpoints_without_coordinates = referenced_node_ids - usable_node_ids
    if endpoints_without_coordinates:
        raise CampusDataError(
            "Some path endpoints refer to nodes with empty point geometries: "
            f"{sorted(endpoints_without_coordinates)}"
        )

    distances = pd.to_numeric(paths["distance_m"], errors="coerce")
    invalid_distances = distances.isna() | ~distances.map(
        lambda value: math.isfinite(float(value)) if pd.notna(value) else False
    ) | (distances <= 0)
    if invalid_distances.any():
        bad_edges = paths.loc[invalid_distances, "edge_id"].tolist()
        raise CampusDataError(
            f"Invalid distance_m values found on edges: {bad_edges}"
        )
    paths["distance_m"] = distances.astype(float)

    return nodes, paths


def prepare_graph_data(nodes, paths, include_non_walkable=False):
    """
    Convert the GeoDataFrames into structures suitable for a graph algorithm.

    Returns:
        graph_nodes: dict keyed by node_id, with x/y and available attributes.
        graph_edges: list of dictionaries containing from_node, to_node,
                     distance_m, and available edge metadata.

    Nodes with empty geometries remain in the original `nodes` GeoDataFrame,
    but are omitted from graph_nodes because they have no usable coordinates.
    """
    graph_nodes = {}

    for _, row in nodes.iterrows():
        geometry = row.geometry
        if geometry is None or geometry.is_empty:
            continue

        node_id = str(row["node_id"])
        graph_nodes[node_id] = {
            "x": float(geometry.x),
            "y": float(geometry.y),
        }

        for field in ("name_en", "name_zh", "node_type"):
            if field in nodes.columns:
                graph_nodes[node_id][field] = row[field]

    graph_edges = []

    for _, row in paths.iterrows():
        walkable_value = row["walkable"]
        if isinstance(walkable_value, str):
            is_walkable = walkable_value.strip().lower() in {
                "true", "1", "yes", "y"
            }
        else:
            is_walkable = bool(walkable_value)

        if not include_non_walkable and not is_walkable:
            continue

        from_node = str(row["from_node"])
        to_node = str(row["to_node"])

        # Protect the graph from edges whose endpoints have no usable points.
        if from_node not in graph_nodes or to_node not in graph_nodes:
            continue

        edge = {
            "edge_id": str(row["edge_id"]),
            "from_node": from_node,
            "to_node": to_node,
            "distance_m": float(row["distance_m"]),
            "direction": row["direction"] if "direction" in paths.columns else None,
            "walkable": is_walkable,
        }

        graph_edges.append(edge)

    return graph_nodes, graph_edges


def print_data_summary(nodes, paths, graph_nodes=None, graph_edges=None):
    """Print a compact summary of the loaded GIS and graph-ready data."""
    empty_node_geometry = nodes.geometry.isna() | nodes.geometry.is_empty

    print("\n========== ZUST GPS DATA SUMMARY ==========")
    print(f"Node records:                 {len(nodes)}")
    print(f"Path records:                 {len(paths)}")
    print(f"CRS:                          {nodes.crs}")
    print(f"Nodes with empty geometry:    {int(empty_node_geometry.sum())}")
    print(f"Nodes with usable geometry:   {int((~empty_node_geometry).sum())}")

    if graph_nodes is not None:
        print(f"Graph-ready nodes:            {len(graph_nodes)}")
    if graph_edges is not None:
        print(f"Graph-ready walkable paths:   {len(graph_edges)}")

    print("===========================================\n")


if __name__ == "__main__":
    try:
        campus_nodes, campus_paths = load_campus_data()
        graph_nodes, graph_edges = prepare_graph_data(
            campus_nodes, campus_paths
        )
        print_data_summary(
            campus_nodes, campus_paths, graph_nodes, graph_edges
        )
        print("Data loaded successfully.")
    except CampusDataError as error:
        print(f"\nDATA LOADING ERROR:\n{error}")
