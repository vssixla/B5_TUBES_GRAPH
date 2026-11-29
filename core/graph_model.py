"""Topologi tak berarah. Kedua solver berbagi input, masing-masing memiliki state."""

from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class Node:
    node_id: str
    device_name: str
    area: str
    floor: str
    function: str
    x: int
    y: int
    floor_number: int
    network_role: str

    def to_dict(self):
        return asdict(self)


@dataclass(frozen=True)
class Edge:
    edge_id: str
    source: str
    target: str
    weight_cm: int
    edge_type: str = ""

    def to_dict(self):
        return asdict(self)


class SpatialGraphModel:
    def __init__(self, nodes, edges, metadata=None, plan=None):
        self.nodes, self.edges = tuple(nodes), tuple(edges)
        self.node_ids = tuple(n.node_id for n in nodes)
        self.by_id = {e.edge_id: e for e in edges}
        self.metadata = metadata or {}
        self.center = self.metadata.get("control_node", self.node_ids[0])
        self.plan = plan or {}
        self.adjacency = {n: {} for n in self.node_ids}
        if len(set(self.node_ids)) != len(nodes) or len(self.by_id) != len(edges):
            raise ValueError("ID perangkat atau kabel duplikat.")
        for e in edges:
            if (
                e.source not in self.adjacency
                or e.target not in self.adjacency
                or e.source == e.target
            ):
                raise ValueError(f"Endpoint {e.edge_id} tidak valid.")
            if e.target in self.adjacency[e.source]:
                raise ValueError(f"Sambungan paralel {e.edge_id}.")
            if type(e.weight_cm) is not int or e.weight_cm <= 0:
                raise ValueError(f"Bobot {e.edge_id} harus sentimeter bulat positif.")
            self.adjacency[e.source][e.target] = self.adjacency[e.target][e.source] = (
                e.edge_id
            )

    def get_topology_dict(self):
        return {
            "nodes": [n.to_dict() for n in self.nodes],
            "edges": [e.to_dict() for e in self.edges],
            "center": self.center,
            "case_id": self.metadata.get("case_id"),
            "calibration": self.metadata.get("calibration"),
        }

    def active_edges(self, failed_ids):
        failed = set(failed_ids)
        return [e for e in self.edges if e.edge_id not in failed]
