import json
import pytest
from core.simulation_runner import SimulationRunner
from core.simulation_observers import JsonTraceObserver
from scripts.cli_utils import cases_for, run_case
from .test_mst import compare

@pytest.mark.parametrize("num", range(1, 9))
def test_cases(graph, num):
    runner = SimulationRunner(graph)
    case = cases_for(graph)[f"TC-{num:02}"]
    reports = list(run_case(runner, case["events"]))
    expected = case["expected"]
    for r in reports:
        compare(graph, r)
    r = reports[-1]
    assert (
        r["results"]["kruskal"]["total_cm"],
        r["center_reachable_count"],
        r["component_count"],
    ) == (expected["total_cm"], expected["reachable"], expected["components"])
    if num == 8:
        assert r["failed_edge_ids"] == [] and r["iteration"] == 0
    if num == 3:
        assert r["results"]["dynamic_mst"]["replacements"] == [
            {"removed": "R03", "replacement": "R04"}
        ]


def test_atomic_inputs_and_reset(graph):
    runner = SimulationRunner(graph)
    with pytest.raises(ValueError):
        runner.fail(["R03"])
    runner.build()
    runner.fail(["R03"])
    for ids in (None, [], [12], ["R03"], ["R06", "R88"], ["R51", "R51"]):
        with pytest.raises(ValueError):
            runner.fail(ids)
        assert runner.iteration == 1 and runner.failed == ["R03"]
    runner.reset()
    assert (
        runner.baseline is None
        and runner.failed == []
        and not runner.solvers["dynamic_mst"].built
    )


def test_observer_and_trace(graph, tmp_path):
    out = tmp_path / "trace.json"
    runner = SimulationRunner(graph, [JsonTraceObserver(out)])
    runner.build()
    runner.fail(["R01"])
    reports = json.loads(out.read_text())
    assert [r["iteration"] for r in reports] == [0, 1]
    for name, r in reports[0]["results"].items():
        assert [
            e["mutations"]["edge_id"]
            for e in r["trace"]
            if e["event_type"] == "EDGE_ADDED"
        ] == r["selected_edge_ids"]
    retained = reports[1]["results"]["dynamic_mst"]
    assert retained["operations"]["edge_checks"] == 0
    assert [t["event_type"] for t in retained["trace"]] == [
        "EDGE_REMOVED",
        "TREE_RETAINED",
        "FINISH",
    ]
