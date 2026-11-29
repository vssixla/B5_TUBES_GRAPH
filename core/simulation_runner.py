"""State per sesi; satu batch = satu iterasi, urutan ID leksikografis."""

from copy import deepcopy
from time import perf_counter_ns
from algorithms.registry import AlgorithmRegistry
from .analysis import certify, connected_components


class SimulationRunner:
    def __init__(self, graph, observers=()):
        self.model = graph
        self.observers = list(observers)
        self.reset()

    def attach(self, observer):
        self.observers.append(observer)

    def reset(self):
        self.solvers = {
            k: AlgorithmRegistry.create(k, self.model)
            for k in self.model.metadata.get("algorithms", ("kruskal", "dynamic_mst"))
        }
        self.failed = []
        self.iteration = 0
        self.baseline = None

    def dataset(self):
        return self.model.get_topology_dict()

    def build(self):
        if self.baseline is not None:
            raise ValueError("MST sudah dibangun.")
        return self._advance([])

    def fail(self, ids):
        event = {"type": "EDGE_REMOVED", "edge_ids": ids}
        ordered = self.solvers["kruskal"].check_event(event)
        return self._advance(ordered)

    def _advance(self, ids):
        # Kerjakan pada salinan sesi. Dua solver dan iterasi baru dikomit bersama
        # setelah sertifikasi. Salinan tidak termasuk pengukuran waktu.
        solvers = deepcopy(
            self.solvers,
            {
                id(self.model): self.model,
                id(self.model.adjacency): self.model.adjacency,
            },
        )
        event = {"type": "EDGE_REMOVED", "edge_ids": ids}
        results = {}
        for name, s in solvers.items():
            t = perf_counter_ns()
            selected, total = s.handle_dynamic_event(event) if ids else s.run()
            ms = (perf_counter_ns() - t) / 1e6
            results[name] = dict(
                selected_edge_ids=selected,
                total_cm=total,
                total_m=total / 100,
                selected_edge_count=len(selected),
                computation_ms=ms,
                operations=s.operations,
                trace=s.delta_logs,
                update_status=s.status,
                replacements=s.replacements,
            )
        active = solvers["dynamic_mst"].active
        components = connected_components(self.model.node_ids, active.values())
        connected = len(components) == 1
        reachable = next(group for group in components if self.model.center in group)
        baseline = (
            self.baseline
            if self.baseline is not None
            else results["kruskal"]["total_cm"]
        )
        if results["kruskal"]["total_cm"] != results["dynamic_mst"]["total_cm"]:
            raise ValueError("Bobot kedua algoritma berbeda.")
        for r in results.values():
            r["optimal"] = certify(
                self.model, active, r["selected_edge_ids"], r["total_cm"], components
            )
            r["delta_m"] = (r["total_cm"] - baseline) / 100 if connected else None
            r["delta_percent"] = (
                (r["total_cm"] - baseline) * 100 / baseline
                if connected and baseline
                else None
            )
        self.baseline, self.solvers = baseline, solvers
        self.iteration += bool(ids)
        self.failed.extend(ids)
        report = dict(
            case_id=self.model.metadata.get("case_id"),
            iteration=self.iteration,
            newly_failed=ids,
            failed_edge_ids=self.failed.copy(),
            node_count=len(self.model.nodes),
            active_edge_count=len(active),
            component_count=len(components),
            components=components,
            center_reachable_count=len(reachable),
            unreachable_nodes=sorted(set(self.model.node_ids) - set(reachable)),
            connected=connected,
            solution="MST" if connected else "MSF",
            results=results,
            validation_passed=True,
        )
        for observer in self.observers:
            observer.on_result(report)
        return report

    def execute(self, events=None):
        yield self.build()
        for event in self.model.plan["events"] if events is None else events:
            yield self.fail(event["edge_ids"])
