"""Jalankan TC-01 sampai TC-08 tanpa menyalakan server web."""

from cases.scenario_loader import load_scenario
from config.settings import DEFAULT_SCENARIO
from core.simulation_runner import SimulationRunner
from scripts.cli_utils import cases_for, run_case


def meter(cm):
    return f"{cm / 100:.2f}".replace(".", ",") + " m"


def run_tests(graph, cases):
    passed = 0
    print("Pengujian jaringan gudang | Kruskal dan Dynamic MST")
    for case, spec in cases.items():
        print(f"\n{case} | {spec['title']}")
        try:
            # Setiap kasus memulai sesi baru. Event dalam satu kasus tetap kumulatif.
            reports = list(run_case(SimulationRunner(graph), spec["events"]))
        except ValueError as error:
            print(f"  GAGAL | {error}")
            continue

        final = reports[-1]
        results = final["results"]
        kruskal = results["kruskal"]["total_cm"]
        dynamic = results["dynamic_mst"]["total_cm"]
        reachable = final["center_reachable_count"]
        components = final["component_count"]
        expected = spec["expected"]
        print(f"  {final['solution']} | Kruskal {meter(kruskal)} | Dynamic MST {meter(dynamic)}")
        print(f"  Akses {graph.center}: {reachable}/{final['node_count']} | Komponen: {components}")

        if (kruskal == dynamic == expected["total_cm"]
                and reachable == expected["reachable"]
                and components == expected["components"]
                and all(report["validation_passed"] for report in reports)):
            passed += 1
            print("  LULUS")
        else:
            print(f"  GAGAL | Target kedua algoritma {meter(expected['total_cm'])}, "
                  f"akses {expected['reachable']}, komponen {expected['components']}.")

    print(f"\nRingkasan: {passed}/{len(cases)} kasus lulus.")
    return 0 if passed == len(cases) else 1


if __name__ == "__main__":
    graph = load_scenario(DEFAULT_SCENARIO)
    raise SystemExit(run_tests(graph, cases_for(graph)))
