"""Konfigurasi terpusat untuk website, runner CLI, dan benchmark."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STATIC_DIR = ROOT / "static"
SCENARIOS_DIR = ROOT / "cases" / "scenarios"
DEFAULT_PORT = 8000
BENCHMARK_ROUNDS = 15
BENCHMARK_BATCH_SIZE = 30
WARMUP_RUNS = 3

OUTPUT_DIR = ROOT / "output"
DEFAULT_YAML_SCENARIO = SCENARIOS_DIR / "case_26_gudang_terbakar.yaml"
DEFAULT_SCENARIO = DEFAULT_YAML_SCENARIO
DEFAULT_INFINITY_REPRESENTATION = "infinity"
JSON_INDENT = 2
ENSURE_ASCII = False
