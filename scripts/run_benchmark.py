"""Timer hanya mengapit solver. Setiap sampel mulai pada snapshot identik."""

import argparse
import platform
import random
import sys
from pathlib import Path
from statistics import median
from time import perf_counter_ns
from algorithms.registry import AlgorithmRegistry
from cases.scenario_loader import load_scenario
from config.settings import (
    DEFAULT_SCENARIO,
    OUTPUT_DIR,
    BENCHMARK_ROUNDS,
    BENCHMARK_BATCH_SIZE,
    WARMUP_RUNS,
)
from core.graph_model import SpatialGraphModel, Node, Edge
from core.analysis import connected_components, certify
from tracer.exports import write_tables


def synthetic(size):
    rng = random.Random(26 + size)
    nodes = [Node(f"S{i}", "", "", "", "", i, 0, 1, "") for i in range(size)]
    pairs = {(i, i + 1) for i in range(size - 1)}
    while len(pairs) < 3 * size:
        pairs.add(tuple(sorted(rng.sample(range(size), 2))))
    edges = [
        Edge(f"S{i:05}", nodes[a].node_id, nodes[b].node_id, rng.randint(1, 5000))
        for i, (a, b) in enumerate(sorted(pairs))
    ]
    return SpatialGraphModel(
        nodes, edges, {"case_id": f"sintetis_{size}", "control_node": "S0"}
    )


def event(ids):
    return {"type": "EDGE_REMOVED", "edge_ids": ids}


def new_solver(name, graph):
    solver = AlgorithmRegistry.create(name, graph)
    solver.tracing = False
    return solver


def benchmark(graph, groups, rounds, batch):
    rows, previous = [], []
    for index, ids in enumerate([[]] + groups):
        # Satu referensi bersertifikat per snapshot; periksa hasil setiap sampel di luar timer.
        absent = set(i for group in previous + [ids] for i in group)
        active = {e.edge_id: e for e in graph.active_edges(absent)}
        oracle = new_solver("kruskal", graph)
        oracle.active = active.copy()
        chosen, total = oracle.run()
        groups_now = connected_components(graph.node_ids, active.values())
        certify(graph, active, chosen, total, groups_now)
        expected = set(chosen)
        names = ["kruskal", "dynamic_mst"]
        samples = {name: [] for name in names}
        counts = {}
        traced_steps = {}
        for name in names:
            traced = AlgorithmRegistry.create(name, graph)
            traced.run()
            for old_group in previous:
                traced.handle_dynamic_event(event(old_group))
            if ids:
                traced.handle_dynamic_event(event(ids))
            traced_steps[name] = traced.step_count
        for round_no in range(-1, rounds):
            for name in names if round_no % 2 == 0 else reversed(names):
                times = []
                for _ in range(WARMUP_RUNS if round_no < 0 else batch):
                    if ids:
                        solver = new_solver(name, graph)
                        solver.run()
                        for old_group in previous:
                            solver.handle_dynamic_event(event(old_group))
                        update = event(ids)
                        t = perf_counter_ns()
                        selected, weight = solver.handle_dynamic_event(update)
                    else:
                        t = perf_counter_ns()
                        solver = new_solver(name, graph)
                        selected, weight = solver.run()
                    elapsed = perf_counter_ns() - t
                    if weight != total:
                        raise AssertionError("Bobot benchmark berbeda.")
                    if set(selected) != expected:
                        certify(graph, active, selected, weight, groups_now)
                    times.append(elapsed / 1e6)
                    counts[name] = solver.operations
                    # Lepaskan state sampel sebelum timer inisialisasi berikutnya.
                    del solver
                if round_no >= 0:
                    samples[name].append(median(times))
        medians = {name: median(v) for name, v in samples.items()}
        for name, ms in medians.items():
            rows.append(
                dict(
                    scenario_id=graph.metadata["case_id"],
                    vertices=len(graph.nodes),
                    iteration=index,
                    phase="update" if ids else "init",
                    newly_failed=",".join(ids),
                    algorithm=name,
                    active_edges=len(active),
                    selected_edges=len(chosen),
                    total_m=total / 100,
                    components=len(groups_now),
                    panel_reach=len(next(g for g in groups_now if graph.center in g)),
                    median_ms=ms,
                    speedup=medians["kruskal"] / medians["dynamic_mst"],
                    **counts[name],
                    trace_steps_separate_run=traced_steps[name],
                    optimal=True,
                    rounds=rounds,
                    batch=batch,
                    warmup=WARMUP_RUNS,
                    python=sys.version.split()[0],
                    platform=platform.platform(),
                )
            )
        print(
            f"{graph.metadata['case_id']} {','.join(ids) or 'init'}: "
            f"K {medians['kruskal']:.5f} ms | D {medians['dynamic_mst']:.5f} ms"
        )
        if ids:
            previous.append(ids)
    return rows


def main():
    p = argparse.ArgumentParser(
        description="Median per putaran dan median antarputaran."
    )
    p.add_argument("--scenario", type=Path, default=DEFAULT_SCENARIO)
    p.add_argument("--rounds", type=int, default=BENCHMARK_ROUNDS)
    p.add_argument("--batch", type=int, default=BENCHMARK_BATCH_SIZE)
    p.add_argument("--synthetic", action="store_true")
    p.add_argument(
        "--fail", nargs="+", help="Urutan event kumulatif, koma untuk satu batch."
    )
    p.add_argument("--export", type=Path, default=None)
    args = p.parse_args()
    if min(args.rounds, args.batch) < 1:
        p.error("Jumlah putaran/pengulangan harus positif.")
    try:
        rows = []
        graphs = (
            [synthetic(n) for n in [100, 500, 1000]]
            if args.synthetic
            else [load_scenario(args.scenario)]
        )
        for g in graphs:
            if args.fail:
                groups = [
                    [s.strip().upper() for s in group.split(",")] for group in args.fail
                ]
            elif args.synthetic:
                solver = new_solver("kruskal", g)
                selected = set(solver.run()[0])
                groups = [[min(g.by_id.keys() - selected)], [min(selected)]]
            else:
                groups = [e["edge_ids"] for e in g.plan["events"]]
            rows.extend(benchmark(g, groups, args.rounds, args.batch))
        write_tables(
            rows,
            args.export
            or OUTPUT_DIR / ("synthetic" if args.synthetic else "benchmark"),
        )
    except (ValueError, KeyError, OSError) as exc:
        p.error(str(exc))


if __name__ == "__main__":
    main()
