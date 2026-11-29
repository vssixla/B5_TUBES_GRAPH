"""Observer konsol dan ekspor untuk rangkaian snapshot MST."""

import json
from pathlib import Path


class ConsoleObserver:
    def __init__(self, focus=None):
        self.focus = focus

    def on_result(self, report):
        print(
            f"Iterasi {report['iteration']} | {report['solution']} | gangguan {', '.join(report['newly_failed']) or '—'} | "
            f"{report['active_edge_count']} kabel tersedia | {report['component_count']} komponen | "
            f"akses panel {report['center_reachable_count']}/{report['node_count']}"
        )
        for name, r in report["results"].items():
            if self.focus and name != self.focus:
                continue
            print(
                f"  {name:12} {r['total_m']:.2f} m | {r['selected_edge_count']} kabel | "
                f"{r['computation_ms']:.4f} ms | optimal | {r['update_status']}"
            )


class JsonTraceObserver:
    def __init__(self, path):
        self.path = Path(path)
        self.reports = []

    def on_result(self, report):
        self.reports.append(report)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(
            json.dumps(self.reports, ensure_ascii=False, indent=2), encoding="utf-8"
        )
