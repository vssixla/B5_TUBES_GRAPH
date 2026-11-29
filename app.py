"""Server lokal Python standard library. Jalankan: python app.py."""

import argparse
import json
import os
import secrets
from threading import RLock
from time import monotonic
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit
from cases.scenario_loader import load_scenario
from core.simulation_runner import SimulationRunner
from config.settings import OUTPUT_DIR, STATIC_DIR, DEFAULT_SCENARIO, DEFAULT_PORT


def build_handler(graph):
    from scripts.cli_utils import cases_for, run_case

    cases = cases_for(graph)
    sessions = {}
    lock = RLock()

    def compute(payload):
        if not isinstance(payload, dict):
            raise ValueError("Kirim objek JSON.")
        with lock:
            now = monotonic()
            for token in [
                key for key, entry in sessions.items() if now - entry[1] > 86400
            ]:
                del sessions[token]
            action = payload.get("action")
            if action == "build":
                token = secrets.token_urlsafe(24)
                runner = SimulationRunner(graph)
                report = runner.build()
                sessions[token] = (runner, now)
                return {"session": token, "report": report}
            token = payload.get("session")
            if not isinstance(token, str) or token not in sessions:
                raise ValueError(
                    "Sesi belum dibangun atau telah berakhir. Reset dan bangun MST."
                )
            runner, _ = sessions[token]
            if action == "reset":
                del sessions[token]
                return {"reset": True}
            if action != "fail" or payload.get("iteration") != runner.iteration:
                raise ValueError(
                    "Perintah atau iterasi tidak sesuai dengan sesi aktif."
                )
            report = runner.fail(payload.get("edge_ids"))
            sessions[token] = (runner, now)
            return {"session": token, "report": report}

    class Handler(SimpleHTTPRequestHandler):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, directory=str(STATIC_DIR), **kwargs)

        def translate_path(self, path):
            if urlsplit(path).path == "/visualizer/graph.js":
                return str(STATIC_DIR.parent / "visualizer" / "graph.js")
            return super().translate_path(path)

        def send_json(self, value, status=200):
            data = json.dumps(value, ensure_ascii=False, allow_nan=False).encode(
                "utf-8"
            )
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(data)

        def do_GET(self):
            path = urlsplit(self.path).path
            if path == "/api/graph":
                return self.send_json(graph.get_topology_dict())
            if path == "/api/cases":
                return self.send_json({k: v["title"] for k, v in cases.items()})
            if path == "/api/benchmark":
                target = OUTPUT_DIR / "benchmark.json"
                return self.send_json(
                    json.loads(target.read_text(encoding="utf-8"))
                    if target.exists()
                    else []
                )
            if path.startswith("/api/"):
                return self.send_json({"error": "Endpoint tidak ditemukan."}, 404)
            return super().do_GET()

        def do_POST(self):
            path = urlsplit(self.path).path
            if path not in ("/api/compute", "/api/test-case"):
                return self.send_json({"error": "Endpoint tidak ditemukan."}, 404)
            try:
                length = int(self.headers.get("Content-Length", "0"))
                if not 0 < length <= 16000:
                    raise ValueError("Ukuran request tidak valid.")
                payload = json.loads(self.rfile.read(length))
                if path == "/api/test-case":
                    key = payload.get("case") if isinstance(payload, dict) else None
                    if not isinstance(key, str) or key not in cases:
                        raise ValueError("Test case tidak ditemukan.")
                    results = list(
                        run_case(SimulationRunner(graph), cases[key]["events"])
                    )
                    result = [
                        {
                            "iteration": r["iteration"],
                            "new": r["newly_failed"],
                            "solution": r["solution"],
                            "total_m": r["results"]["kruskal"]["total_m"],
                            "reach": r["center_reachable_count"],
                            "optimal": r["validation_passed"],
                        }
                        for r in results
                    ]
                else:
                    result = compute(payload)
                self.send_json(result)
            except (ValueError, TypeError, UnicodeDecodeError) as exc:
                self.send_json({"error": str(exc)}, 400)
            except Exception:
                self.send_json(
                    {"error": "Perhitungan gagal. Periksa terminal server."}, 500
                )
                raise

    return Handler


def create_server(host="127.0.0.1", port=DEFAULT_PORT):
    graph = load_scenario(DEFAULT_SCENARIO)
    return ThreadingHTTPServer((host, port), build_handler(graph))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Warehouse MST Simulator")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument(
        "--port", type=int, default=int(os.getenv("PORT", str(DEFAULT_PORT)))
    )
    parser.add_argument("--strictPort", action="store_true", help=argparse.SUPPRESS)
    args = parser.parse_args()
    server = create_server(args.host, args.port)
    print(
        f"Warehouse MST Simulator: http://{args.host}:{server.server_port}", flush=True
    )
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServer dihentikan.")
    finally:
        server.server_close()
