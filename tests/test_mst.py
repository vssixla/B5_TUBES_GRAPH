"""Oracle independen berbasis heap (Prim versi awal) dan enumerasi pada graf kecil."""

import itertools
import random
from heapq import heappush, heappop
import pytest
from algorithms.spanning_tree.union_find import UnionFind
from algorithms.registry import AlgorithmRegistry
from core.analysis import certify, connected_components
from core.graph_model import Edge, Node, SpatialGraphModel
from core.simulation_runner import SimulationRunner


def oracle(nodes, edges):
    adjacency = {n: [] for n in nodes}
    for e in edges:
        adjacency[e.source].append((e.weight_cm, e.target))
        adjacency[e.target].append((e.weight_cm, e.source))
    visited, groups, total = set(), [], 0
    for root in nodes:
        if root in visited:
            continue
        heap, component = [(0, root)], set()
        while heap:
            weight, n = heappop(heap)
            if n in visited:
                continue
            visited.add(n)
            component.add(n)
            total += weight
            for item in adjacency[n]:
                if item[1] not in visited:
                    heappush(heap, item)
        groups.append(component)
    return total, groups


def compare(graph, r):
    total, groups = oracle(graph.node_ids, graph.active_edges(r["failed_edge_ids"]))
    assert {frozenset(g) for g in r["components"]} == {frozenset(g) for g in groups}
    assert r["center_reachable_count"] == len(
        next(g for g in groups if graph.center in g)
    )
    for result in r["results"].values():
        assert result["optimal"] and result["total_cm"] == total
        assert result["selected_edge_count"] == len(graph.nodes) - len(groups)


def test_union_find():
    uf = UnionFind(iter("abc"))
    assert (
        uf.union("a", "b")
        and uf.union("b", "c")
        and not uf.union("a", "c")
        and uf.count == 1
    )


@pytest.mark.parametrize("i", range(1, 53))
def test_each_single_deletion(graph, i):
    runner = SimulationRunner(graph)
    compare(graph, runner.build())
    r = runner.fail([f"R{i:02}"])
    compare(graph, r)
    assert r["connected"]


@pytest.mark.parametrize("seed", [1, 26, 70])
def test_full_random_deletion(graph, seed):
    ids = list(graph.by_id)
    random.Random(seed).shuffle(ids)
    runner = SimulationRunner(graph)
    runner.build()
    for i in ids:
        r = runner.fail([i])
        compare(graph, r)
    assert (
        r["component_count"],
        r["center_reachable_count"],
        r["active_edge_count"],
    ) == (29, 1, 0)


def test_multiple_optima_and_exhaustive():
    nodes = [Node(n, "", "", "", "", 0, 0, 1, "") for n in "abcd"]
    pairs = list(itertools.combinations("abcd", 2))
    for seed in range(16):
        rng = random.Random(seed)
        edges = [
            Edge(str(i), a, b, rng.randint(1, 2)) for i, (a, b) in enumerate(pairs)
        ]
        graph = SpatialGraphModel(nodes, edges)
        runner = SimulationRunner(graph)
        report = runner.build()
        for i in ["0", "2", "3"]:
            active = graph.active_edges(report["failed_edge_ids"])
            k = len(nodes) - len(connected_components(graph.node_ids, active))
            options = [
                sum(e.weight_cm for e in subset)
                for subset in itertools.combinations(active, k)
                if len(connected_components(graph.node_ids, subset)) == len(nodes) - k
            ]
            assert report["results"]["dynamic_mst"]["total_cm"] == min(options)
            report = runner.fail([i])
    edges = [Edge("A", "a", "b", 1), Edge("B", "b", "c", 1), Edge("C", "c", "a", 1)]
    g = SpatialGraphModel(nodes, edges)
    for chosen in (["A", "B"], ["B", "C"]):
        assert certify(g, g.by_id, chosen, 2, [["a", "b", "c"], ["d"]])


def test_invalid_certificate(graph):
    s = AlgorithmRegistry.create("kruskal", graph)
    chosen, total = s.run()
    for ids, weight in [
        (chosen, total + 1),
        (chosen[:-1], total),
        (chosen[:-1] + [chosen[0]], total),
    ]:
        with pytest.raises(ValueError):
            certify(graph, graph.by_id, ids, weight, [list(graph.node_ids)])
    alternative = ["R04" if i == "R03" else i for i in chosen]
    with pytest.raises(ValueError, match="minimal"):
        certify(graph, graph.by_id, alternative, total + 888, [list(graph.node_ids)])
