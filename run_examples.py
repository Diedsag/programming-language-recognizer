import subprocess
import sys
from pathlib import Path


def numeric_key(path: Path):
    try:
        return 0, int(path.stem), path.name
    except ValueError:
        return 1, 0, path.name.lower()


def main() -> int:
    examples = sorted(Path("examples").glob("*.txt"), key=numeric_key)

    if not examples:
        print("No examples found")
        return 1

    for path in examples:
        print(f"=== {path} ===")

        proc = subprocess.run(
            [sys.executable, "main.py", str(path)],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )

        if proc.stdout.strip():
            print(proc.stdout.strip())

        if proc.stderr.strip():
            print(proc.stderr.strip())

        print(f"Exit code: {proc.returncode}")
        print()

    return 0


if __name__ == "__main__":
    raise SystemExit(main())