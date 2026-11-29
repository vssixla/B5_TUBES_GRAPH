from algorithms.registry import AlgorithmRegistry
from algorithms.spanning_tree.kruskal import KruskalAlgorithm
from algorithms.spanning_tree.dynamic_mst import DynamicMST
from core.base_algorithm import BaseGraphAlgorithm


def test_scaffolding(graph, monkeypatch):
    assert issubclass(DynamicMST, KruskalAlgorithm) and issubclass(
        KruskalAlgorithm, BaseGraphAlgorithm
    )
    solver = AlgorithmRegistry.create("spanning_tree", graph)
    chosen, cost = solver.run()
    assert len(chosen) == 28 and cost == 18442

    def forbidden(*args):
        raise AssertionError("Rekomputasi saat update dinamis.")

    monkeypatch.setattr(KruskalAlgorithm, "run", forbidden)
    for ev in graph.plan["events"]:
        solver.handle_dynamic_event(ev)
        assert [s["step"] for s in solver.delta_logs] == list(
            range(1, solver.step_count + 1)
        )
        assert solver.delta_logs[-1]["event_type"] == "FINISH"
        assert all(
            t["mutations"]["algorithm"] == "dynamic_mst" for t in solver.delta_logs
        )
    solver.tracing = False
    solver.handle_dynamic_event({"type": "EDGE_REMOVED", "edge_ids": ["R05"]})
    assert solver.delta_logs == [] and solver.step_count == 0
