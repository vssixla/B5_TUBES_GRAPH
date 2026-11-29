from pathlib import Path
import yaml
from core.graph_model import Node, Edge, SpatialGraphModel
from core.weight_calculator import validate_routes
from core.analysis import connected_components


class ScenarioLoader:
    def __init__(self, yaml_file_path):
        with Path(yaml_file_path).open(encoding="utf-8") as stream:
            self.data = yaml.safe_load(stream)
        if (
            not isinstance(self.data, dict)
            or not {"metadata", "topology", "execution_plan"} <= self.data.keys()
        ):
            raise ValueError("Manifest kasus belum lengkap.")

    def get_metadata(self):
        return self.data["metadata"]

    def get_execution_plan(self):
        return self.data["execution_plan"]

    def build_graph_model(self):
        topo = self.data["topology"]
        meta = self.get_metadata()
        if (
            meta["graph_type"],
            meta["weight_unit"],
            meta["display_unit"],
            meta["control_node"],
        ) != ("simple_undirected_weighted", "cm", "m", "N01"):
            raise ValueError("Jenis graf, pusat atau satuan tidak sesuai model.")
        if set(meta.get("algorithms", ())) != {"kruskal", "dynamic_mst"}:
            raise ValueError("Manifest harus memasangkan Kruskal dengan Dynamic MST.")
        nodes = [
            Node(
                r["id"],
                r["label"],
                r["area"],
                r["floor"],
                r["function"],
                *r["pos"],
                r["floor_number"],
                r["network_role"],
            )
            for r in topo["nodes"]
        ]
        edges = [
            Edge(r["edge_id"], r["from"], r["to"], r["weight"], r["edge_type"])
            for r in topo["edges"]
        ]
        graph = SpatialGraphModel(nodes, edges, meta, self.get_execution_plan())
        if set(graph.node_ids) != {f"N{i:02}" for i in range(1, 30)} or set(
            graph.by_id
        ) != {f"R{i:02}" for i in range(1, 53)}:
            raise ValueError("ID atau jumlah vertex/edge berbeda dari Pilar 2.")
        if (
            sum(n.floor_number == 1 for n in nodes) != 18
            or sum(n.floor_number == 2 for n in nodes) != 11
        ):
            raise ValueError("Pembagian perangkat antarlantai tidak sesuai.")
        validate_routes(graph, topo["edges"])
        if len(connected_components(graph.node_ids, edges)) != 1:
            raise ValueError("Dataset awal harus terhubung.")
        seen = set()
        for i, event in enumerate(graph.plan["events"], 1):
            ids = event.get("edge_ids", [])
            if (
                event["type"] != "EDGE_REMOVED"
                or event["step"] != i
                or not ids
                or len(set(ids)) != len(ids)
                or seen.intersection(ids)
                or set(ids) - graph.by_id.keys()
            ):
                raise ValueError(f"Event ke-{i} tidak valid.")
            if "target_edge" in event and (
                len(ids) != 1
                or set(event["target_edge"])
                != {graph.by_id[ids[0]].source, graph.by_id[ids[0]].target}
            ):
                raise ValueError("Endpoint event tidak cocok dengan ID.")
            seen.update(ids)
        return graph


def load_scenario(path):
    return ScenarioLoader(path).build_graph_model()
