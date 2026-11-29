import csv
import pytest
from cases.scenario_loader import ScenarioLoader
from core.weight_calculator import cable_lengths
from config.settings import DEFAULT_SCENARIO


def test_dataset(graph):
    assert (len(graph.nodes), len(graph.edges), graph.center) == (29, 52, "N01")
    assert sum(n.floor_number == 1 for n in graph.nodes) == 18
    directory = DEFAULT_SCENARIO.parent / "case_26_gudang_terbakar"
    nodes = {n.node_id: n for n in graph.nodes}
    for r in csv.DictReader(
        (directory / "nodes.csv").read_text(encoding="utf-8-sig").splitlines()
    ):
        assert {k: str(v) for k, v in nodes[r["node_id"]].to_dict().items()} == r
    for r in csv.DictReader(
        (directory / "edges.csv").read_text(encoding="utf-8-sig").splitlines()
    ):
        e = graph.by_id[r["edge_id"]]
        assert (e.source, e.target, e.edge_type, e.weight_cm) == (
            r["source"],
            r["target"],
            r["edge_type"],
            int(r["weight_cm"]),
        )
        planar, vertical = cable_lengths(
            nodes[e.source], nodes[e.target], graph.metadata["calibration"]
        )
        assert (planar, vertical) == (
            int(r["route_horizontal_cm"]),
            int(r["route_vertical_cm"]),
        )
    assert sum(e.weight_cm for e in graph.edges) == 48110


@pytest.mark.parametrize(
    "field,value",
    [
        ("to", "N00"),
        ("to", "N15"),
        ("weight", 1),
        ("weight_m", 1),
        ("edge_type", "interfloor"),
        ("route_vertical_cm", 1),
    ],
)
def test_reject_corrupt_edge(field, value):
    loader = ScenarioLoader(DEFAULT_SCENARIO)
    loader.data["topology"]["edges"][0][field] = value
    with pytest.raises(ValueError):
        loader.build_graph_model()


def test_reject_parallel():
    loader = ScenarioLoader(DEFAULT_SCENARIO)
    edges = loader.data["topology"]["edges"]
    edges[1].update({"from": edges[0]["to"], "to": edges[0]["from"]})
    with pytest.raises(ValueError, match="paralel"):
        loader.build_graph_model()


def test_incomplete_manifest(tmp_path):
    p = tmp_path / "case.yaml"
    p.write_text("{}")
    with pytest.raises(ValueError):
        ScenarioLoader(p)
