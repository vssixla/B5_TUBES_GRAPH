"""Kruskal dengan pengurutan (panjang, ID) dan disjoint-set union."""

from core.base_algorithm import BaseGraphAlgorithm
from .union_find import UnionFind


class KruskalAlgorithm(BaseGraphAlgorithm):
    name = "kruskal"
    SUPPORTED_EVENT_TYPES = frozenset({"EDGE_REMOVED"})

    def __init__(self, graph_model):
        super().__init__(graph_model)
        self.active = dict(graph_model.by_id)
        self.selected = {}
        self.total = 0
        self.built = False
        self.clear_metrics()

    def clear_metrics(self):
        self.operations = {"edge_checks": 0, "vertices_visited": 0, "union_attempts": 0}
        self.replacements = []
        self.delta_logs = []
        self.step_count = 0

    def emit(self, kind, edge=None, **values):
        if self.tracing:
            if edge is not None:
                values.update(
                    edge_id=edge.edge_id,
                    weight_cm=edge.weight_cm,
                    endpoints=[edge.source, edge.target],
                )
            self.log_step(kind, {"algorithm": self.name, **values})

    def run(self, start_node=None, goal_node=None):
        self.clear_metrics()
        self.selected.clear()
        self.total = 0
        uf = UnionFind(self.model.node_ids)
        self.emit("INITIALIZE", available=len(self.active))
        for e in sorted(self.active.values(), key=lambda e: (e.weight_cm, e.edge_id)):
            self.operations["edge_checks"] += 1
            self.operations["union_attempts"] += 1
            self.emit("EVALUATE", e)
            if uf.union(e.source, e.target):
                self.selected[e.edge_id] = e
                self.total += e.weight_cm
                self.emit("EDGE_ADDED", e, components=uf.count, total_cm=self.total)
            else:
                self.emit("CYCLE_REJECTED", e, components=uf.count)
            if uf.count == 1:
                break
        self.built = True
        self.status = "Dibangun ulang"
        self.emit(
            "FINISH",
            components=uf.count,
            total_cm=self.total,
            selected_count=len(self.selected),
        )
        return list(self.selected), self.total

    def check_event(self, event):
        if not self.built:
            raise ValueError("Bangun MST terlebih dahulu.")
        ids = event.get("edge_ids")
        if (
            event.get("type") not in self.SUPPORTED_EVENT_TYPES
            or not isinstance(ids, list)
            or not ids
        ):
            raise ValueError("Pilih minimal satu ID kabel.")
        if not all(isinstance(i, str) for i in ids) or len(set(ids)) != len(ids):
            raise ValueError("ID kabel tidak valid atau duplikat.")
        for i in ids:
            if i not in self.model.by_id:
                raise ValueError(f"ID kabel {i} tidak ditemukan.")
            if i not in self.active:
                raise ValueError(f"Kabel {i} sudah rusak.")
        return sorted(ids)

    def handle_dynamic_event(self, event_data):
        for i in self.check_event(event_data):
            del self.active[i]
        return self.run()
