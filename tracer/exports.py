import csv
import json
from pathlib import Path


def write_tables(rows, target):
    stem = Path(target)
    stem.parent.mkdir(parents=True, exist_ok=True)
    stem.with_suffix(".json").write_text(
        json.dumps(rows, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    with stem.with_suffix(".csv").open("w", encoding="utf-8-sig", newline="") as stream:
        w = csv.DictWriter(stream, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def summary_rows(case, report, snapshot):
    for k, r in report["results"].items():
        yield dict(
            scenario_id=case,
            snapshot=snapshot,
            iteration=report["iteration"],
            algorithm=k,
            newly_failed=",".join(report["newly_failed"]),
            failed=",".join(report["failed_edge_ids"]),
            active_edges=report["active_edge_count"],
            selected_edges=r["selected_edge_count"],
            total_m=r["total_m"],
            computation_ms=r["computation_ms"],
            **r["operations"],
            trace_steps=len(r["trace"]),
            components=report["component_count"],
            panel_reach=report["center_reachable_count"],
            solution=report["solution"],
            valid=report["validation_passed"],
            optimal=r["optimal"],
            update_status=r["update_status"],
            replacements=",".join(
                f"{p['removed']}/{p['replacement']}" for p in r["replacements"]
            ),
        )
