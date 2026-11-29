from algorithms.registry import AlgorithmRegistry
from cases.scenario_loader import load_scenario
from config.settings import DEFAULT_SCENARIO
from core.simulation_runner import SimulationRunner
from core.simulation_observers import ConsoleObserver, JsonTraceObserver
from .cli_utils import simulation_args, run_case, cases_for


def interactive(runner):
    print("Perintah: bangun | bakar R03 atau bakar R51,R52 | reset | keluar")
    while True:
        try:
            text = input("mst> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return
        command, _, rest = text.partition(" ")
        try:
            if command.lower() == "keluar":
                return
            if command.lower() == "reset":
                runner.reset()
                for observer in runner.observers:
                    if isinstance(observer, JsonTraceObserver):
                        observer.reports.clear()
                        observer.path.parent.mkdir(exist_ok=True, parents=True)
                        observer.path.write_text("[]", encoding="utf-8")
                print("Graf kandidat dipulihkan. Iterasi 0.")
            elif command.lower() == "bangun":
                runner.build()
            elif command.lower() == "bakar":
                runner.fail(rest.upper().replace(",", " ").split())
            else:
                print("Pilih bangun, bakar, reset, atau keluar.")
        except ValueError as exc:
            print(exc)


def main():
    parser = simulation_args()
    args = parser.parse_args()
    try:
        graph = load_scenario(args.yaml or args.scenario or DEFAULT_SCENARIO)
        focus = AlgorithmRegistry.resolve(args.algorithm) if args.algorithm else None
        observers = [ConsoleObserver(focus)]
        if args.export:
            observers.append(JsonTraceObserver(args.export))
        runner = SimulationRunner(graph, observers)
        if args.interactive:
            return interactive(runner)
        if args.case:
            events = cases_for(graph)[args.case]["events"]
        elif args.fail:
            events = [
                [i.strip().upper() for i in group.split(",")] for group in args.fail
            ]
        elif args.plan or args.yaml or args.scenario:
            events = [e["edge_ids"] for e in graph.plan["events"]]
        else:
            events = []
        for _ in run_case(runner, events):
            pass
    except (OSError, ValueError, KeyError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
