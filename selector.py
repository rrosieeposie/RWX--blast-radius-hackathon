
import json
import re
import sys
from pathlib import Path

DATA = Path("/data")
WORKERS = 8


def split(tests, worker_count):
    workers = [[] for _ in range(worker_count)]
    loads = [0.0] * worker_count

    for test in sorted(
        tests, key=lambda t: (-t["seconds"], t["number"])
    ):
        worker = loads.index(min(loads))
        workers[worker].append(test["number"])
        loads[worker] += test["seconds"]

    return [w for w in workers if w]


def main():
    tests = json.loads(
        (DATA / "tests.json").read_text(encoding="utf-8")
    )["tests"]

    by_file = {}
    for test in tests:
        by_file.setdefault(test["file"], []).append(test)

    all_files = set(by_file)
    dialect_tests = {
        f for f in all_files
        if f.startswith("tests/dialects/")
    }

    def add_file(selected, path):
        if path in by_file:
            selected.update(t["number"] for t in by_file[path])

    def add_matching(selected, names):
        for name in names:
            add_file(selected, "tests/" + name)

    def select_for_path(selected, path):
        path = path.replace("\\", "/")

        if path.startswith("tests/") and path.endswith(".py"):
            add_file(selected, path)
            return

        if path.startswith("tests/fixtures/"):
            parts = path.split("/")
            if len(parts) >= 4 and parts[2] == "dialects":
                dialect = parts[3].split(".")[0]
                add_file(selected, f"tests/dialects/test_{dialect}.py")
                add_file(selected, "tests/dialects/test_dialect.py")
            elif len(parts) >= 3:
                area = parts[2]
                if area == "optimizer":
                    add_matching(selected, [
                        "test_optimizer.py",
                        "test_expressions.py",
                        "test_lineage.py",
                    ])
                else:
                    add_file(selected, f"tests/test_{area}.py")
            return

        if not path.startswith("sqlglot/"):
            return

        parts = path.split("/")

        if path in (
            "sqlglot/dialects/dialect.py",
            "sqlglot/dialects/__init__.py",
        ):
            selected.update(
                t["number"]
                for f in dialect_tests
                for t in by_file[f]
            )
            add_matching(selected, [
                "dialects/test_dialect.py",
                "test_dialect_entry_points.py",
                "test_dialect_imports.py",
                "test_transpile.py",
                "test_optimizer.py",
                "test_expressions.py",
            ])
            return

        if len(parts) == 3 and parts[1] in (
            "dialects", "generators", "parsers", "typing"
        ):
            dialect = Path(parts[2]).stem
            add_file(
                selected,
                f"tests/dialects/test_{dialect}.py"
            )
            add_file(selected, "tests/dialects/test_dialect.py")
            add_file(selected, "tests/test_optimizer.py")
            add_file(selected, "tests/test_expressions.py")

            if parts[1] in ("parsers", "generators"):
                add_matching(selected, [
                    "test_parser.py",
                    "test_generator.py",
                    "test_optimizer.py",
                    "test_expressions.py",
                ])
            return

        if path.startswith("sqlglot/optimizer/"):
            add_matching(selected, [
                "test_optimizer.py",
                "test_expressions.py",
                "test_lineage.py",
                "test_schema.py",
                "test_executor.py",
            ])
            return

        if path.startswith("sqlglot/executor/"):
            add_file(selected, "tests/test_executor.py")
            return

        if path.startswith("sqlglot/expressions"):
            add_matching(selected, [
                "test_expressions.py",
                "test_parser.py",
                "test_generator.py",
                "test_optimizer.py",
            ])
            return

        if path.startswith("sqlglot/tokens"):
            add_matching(selected, [
                "test_tokens.py",
                "test_parser.py",
                "test_generator.py",
            ])
            return

        if path.startswith("sqlglot/serde"):
            selected.update(t["number"] for t in tests)
            return

        if path.startswith("sqlglot/lineage"):
            add_matching(selected, [
                "test_lineage.py",
                "test_optimizer.py",
            ])
            return

        selected.update(t["number"] for t in tests)

    for patch in sorted((DATA / "commits").glob("*.patch")):
        selected = set()

        content = patch.read_text(
            encoding="utf-8", errors="replace"
        )

        changed_paths = re.findall(
            r"^\+\+\+ b/(.+)$", content, re.MULTILINE
        )

        deleted_paths = re.findall(
            r"^--- a/(.+)$", content, re.MULTILINE
        )

        paths = set(changed_paths + deleted_paths)

        for path in paths:
            if path != "/dev/null":
                select_for_path(selected, path)

        chosen = [
            t for t in tests if t["number"] in selected
        ]

        workers = (
            split(chosen, min(WORKERS, len(chosen)))
            if chosen else []
        )

        print(json.dumps({
            "commit": patch.stem,
            "workers": workers,
        }))

        print(
            f"{patch.stem}: selected {len(chosen)} of {len(tests)} tests",
            file=sys.stderr,
        )


if __name__ == "__main__":
    main()
