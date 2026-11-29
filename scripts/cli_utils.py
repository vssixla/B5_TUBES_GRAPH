from pathlib import Path
import argparse
import yaml
from config.settings import DEFAULT_SCENARIO


def cases_for(graph):
    directory = DEFAULT_SCENARIO.parent / "case_26_gudang_terbakar"
    cases = yaml.safe_load(
        (directory / "failure_scenarios.yaml").read_text(encoding="utf-8")
    )
    for spec in cases.values():
        spec["events"] = [
            list(sorted(graph.by_id)) if e == "ALL" else e for e in spec["events"]
        ]
    return cases


def run_case(runner, events):
    yield runner.build()
    for event in events:
        if event == "RESET":
            runner.reset()
        elif event == "BUILD":
            yield runner.build()
        else:
            yield runner.fail(event)


def simulation_args():
    parser = argparse.ArgumentParser(
        description="Simulasi perbandingan Kruskal dan Dynamic MST."
    )
    parser.add_argument("yaml", nargs="?", type=Path)
    parser.add_argument("--scenario", type=Path)
    group = parser.add_mutually_exclusive_group()
    group.add_argument(
        "--fail",
        nargs="+",
        metavar="R03",
        help="Setiap argumen satu iterasi; pisahkan batch dengan koma.",
    )
    group.add_argument("--case", choices=[f"TC-{i:02}" for i in range(1, 9)])
    group.add_argument("--plan", action="store_true")
    group.add_argument(
        "--interactive",
        action="store_true",
        help="Terminal interaktif dengan validasi input.",
    )
    parser.add_argument(
        "--algorithm",
        choices=["kruskal", "dynamic_mst", "spanning_tree"],
        help="Fokus keluaran konsol. Sertifikasi tetap membandingkan dua solver.",
    )
    parser.add_argument("--export", type=Path)
    return parser
