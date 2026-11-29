import json
import subprocess
import sys
from threading import Thread
from urllib.request import Request, urlopen
from urllib.error import HTTPError
import pytest
from app import create_server


def test_cli_web_and_isolation(tmp_path):
    output = tmp_path / "cli.json"
    subprocess.run(
        [
            sys.executable,
            "-m",
            "scripts.run_simulation",
            "--fail",
            "R51,R52",
            "--export",
            str(output),
        ],
        check=True,
    )
    cli = json.loads(output.read_text(encoding="utf-8"))
    server = create_server(port=0)
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()

    def post(**payload):
        req = Request(
            f"http://127.0.0.1:{server.server_port}/api/compute",
            data=json.dumps(payload).encode(),
        )
        with urlopen(req) as response:
            return json.load(response)

    try:
        a, b = post(action="build"), post(action="build")
        args = dict(
            action="fail", session=a["session"], iteration=0, edge_ids=["R52", "R51"]
        )
        r = post(**args)["report"]
        assert r["components"] == cli[-1]["components"] and r["newly_failed"] == [
            "R51",
            "R52",
        ]
        for name in r["results"]:
            for k in ("selected_edge_ids", "total_cm", "trace"):
                assert r["results"][name][k] == cli[-1]["results"][name][k]
        with pytest.raises(HTTPError):
            post(**args)
        assert (
            post(action="fail", session=b["session"], iteration=0, edge_ids=["R01"])[
                "report"
            ]["active_edge_count"]
            == 51
        )
        assert post(action="reset", session=a["session"])["reset"]
        with pytest.raises(HTTPError):
            post(**args)
    finally:
        server.shutdown()
        thread.join()
        server.server_close()


def test_interactive_recovers_from_errors():
    run = subprocess.run(
        [sys.executable, "-m", "scripts.run_simulation", "--interactive"],
        input="bakar R03\nbangun\nbakar R88\nbakar R03\nreset\nbangun\nkeluar\n",
        text=True,
        capture_output=True,
        check=True,
    )
    assert "terlebih dahulu" in run.stdout and "R88 tidak ditemukan" in run.stdout
    assert "193.30 m" in run.stdout and run.stdout.count("184.42 m") == 4
