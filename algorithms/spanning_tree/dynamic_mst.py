"""Decremental MST/MSF: pemindaian cut setelah penghapusan edge pohon."""

from .kruskal import KruskalAlgorithm


class DynamicMST(KruskalAlgorithm):
    name = "dynamic_mst"

    def run(self, start_node=None, goal_node=None):
        result = super().run(start_node, goal_node)
        self.tree = {n: set() for n in self.model.node_ids}
        for e in self.selected.values():
            self.tree[e.source].add(e.target)
            self.tree[e.target].add(e.source)
        self.status = "State awal terbentuk"
        return result

    def side_of_cut(self, root):
        side, stack = {root}, [root]
        while stack:
            n = stack.pop()
            self.operations["vertices_visited"] += 1
            for other in self.tree[n]:
                if other not in side:
                    side.add(other)
                    stack.append(other)
        return side

    def handle_dynamic_event(self, event_data):
        ids = self.check_event(event_data)
        self.clear_metrics()
        previous_components = len(self.tree) - len(self.selected)
        self.status = (
            "MST dipertahankan" if previous_components == 1 else "MSF dipertahankan"
        )
        for i in ids:
            e = self.active.pop(i)
            in_tree = i in self.selected
            self.emit("EDGE_REMOVED", e, was_selected=in_tree)
            if not in_tree:
                self.emit("TREE_RETAINED", e, total_cm=self.total)
                continue
            del self.selected[i]
            self.tree[e.source].remove(e.target)
            self.tree[e.target].remove(e.source)
            self.total -= e.weight_cm
            side = self.side_of_cut(e.source)
            self.emit(
                "CUT",
                e,
                side=sorted(side) if self.tracing else None,
                components=len(self.tree) - len(self.selected),
            )
            best = None
            for candidate in self.active.values():
                self.operations["edge_checks"] += 1
                crosses = (candidate.source in side) != (candidate.target in side)
                self.emit("EVALUATE", candidate, crosses_cut=crosses)
                if crosses and (
                    best is None
                    or (candidate.weight_cm, candidate.edge_id)
                    < (best.weight_cm, best.edge_id)
                ):
                    best = candidate
            if best is None:
                self.status = "Graf terputus · MSF"
                self.emit("NO_REPLACEMENT", e)
                continue
            self.selected[best.edge_id] = best
            self.tree[best.source].add(best.target)
            self.tree[best.target].add(best.source)
            self.total += best.weight_cm
            self.replacements.append({"removed": i, "replacement": best.edge_id})
            self.status = (
                "MST direkonstruksi"
                if len(self.selected) == len(self.tree) - 1
                else "MSF diperbarui"
            )
            self.emit("REPLACEMENT", best, replaces=i, total_cm=self.total)
        self.emit(
            "FINISH",
            total_cm=self.total,
            components=len(self.tree) - len(self.selected),
            selected_count=len(self.selected),
        )
        return list(self.selected), self.total
