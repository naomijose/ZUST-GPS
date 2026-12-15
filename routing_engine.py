"""Compatibility adapter for the project's data-structures routing pipeline."""

import sys
from importlib import import_module
from pathlib import Path

_DATA_STRUCTURES_DIR = Path(__file__).resolve().parent / "data_structures"
_DATA_STRUCTURES_PATH = str(_DATA_STRUCTURES_DIR)
if _DATA_STRUCTURES_PATH not in sys.path:
    sys.path.insert(0, _DATA_STRUCTURES_PATH)

_Queue = import_module("custom_queue").Queue
_process_requests = import_module("navigation").process_requests
_build_graph = import_module("routing").build_graph


def find_shortest_route(nodes, edges, start_id, end_id):
    """Return the app's route shape using the provided graph/queue algorithms."""
    if start_id not in nodes:
        raise ValueError(f"Unknown start node: {start_id}")
    if end_id not in nodes:
        raise ValueError(f"Unknown destination node: {end_id}")

    pending_requests = _Queue()
    pending_requests.enqueue((start_id, end_id))
    requests = []
    while not pending_requests.is_empty():
        requests.append(pending_requests.dequeue())

    graph = _build_graph(nodes, edges)
    result = _process_requests(graph, requests)[0]
    if not result["success"]:
        raise ValueError("No walkable route exists between these locations.")

    return {
        "path": result["path"],
        "distance_m": round(result["distance"], 2),
    }
