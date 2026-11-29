import argparse
import json
from pathlib import Path
from config.settings import OUTPUT_DIR, DEFAULT_SCENARIO
from cases.scenario_loader import load_scenario
from core.simulation_runner import SimulationRunner
from scripts.cli_utils import cases_for, run_case
from tracer.exports import summary_rows, write_tables


def main():
    p = argparse.ArgumentParser(description="Jalankan delapan eksperimen independen.")
    p.add_argument("--out", type=Path, default=OUTPUT_DIR)
    args = p.parse_args()
    graph = load_scenario(DEFAULT_SCENARIO)
    rows = []
    for case, spec in cases_for(graph).items():
        reports = list(run_case(SimulationRunner(graph), spec["events"]))
        for index, report in enumerate(reports):
            rows.extend(summary_rows(case, report, index))
        traces = args.out / "traces"
        traces.mkdir(exist_ok=True, parents=True)
        (traces / f"{case}.json").write_text(
            json.dumps(reports, ensure_ascii=False), encoding="utf-8"
        )
        final = reports[-1]
        print(
            f"{case} {spec['title']}: {final['solution']} {final['results']['kruskal']['total_m']:.2f} m, "
            f"akses {final['center_reachable_count']}/{final['node_count']}"
        )
    write_tables(rows, args.out / "experiments")


if __name__ == "__main__":
    main()
