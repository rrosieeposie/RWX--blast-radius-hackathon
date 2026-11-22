
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path("/sqlglot")
OUTPUT = Path("/app/coverage_map.json")
PLUGIN = Path("/app/coverage_plugin.py")

PLUGIN.write_text("""
from coverage import Coverage

def pytest_runtest_setup(item):
    cov = Coverage.current()
    if cov:
        cov.switch_context(item.nodeid)
""")

env = os.environ.copy()
env["PYTHONPATH"] = "/app:/sqlglot"
env["SKIP_INTEGRATION"] = "0"

print("Building per-test coverage map...", file=sys.stderr)

try:
    subprocess.run(
        [
            sys.executable,
            "-m", "coverage", "run",
            "--source=sqlglot",
            "-m", "pytest",
            "-q",
            "-p", "coverage_plugin",
            "tests",
        ],
        cwd=ROOT,
        env=env,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        timeout=480,
    )

    subprocess.run(
        [
            sys.executable,
            "-m", "coverage", "json",
            "--show-contexts",
            "-o", str(OUTPUT),
        ],
        cwd=ROOT,
        env=env,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        check=True,
    )

    report = json.loads(OUTPUT.read_text(encoding="utf-8"))
    result = {}

    for source, details in report.get("files", {}).items():
        lines = details.get("contexts", {})
        for line, contexts in lines.items():
            for test_id in contexts:
                if "::" not in test_id:
                    continue
                result.setdefault(test_id, {}).setdefault(source, []).append(
                    int(line)
                )

    OUTPUT.write_text(json.dumps(result), encoding="utf-8")
    print(f"Coverage recorded for {len(result)} tests.", file=sys.stderr)

except Exception as error:
    print(f"Coverage generation failed: {error}", file=sys.stderr)
    OUTPUT.write_text("{}", encoding="utf-8")
