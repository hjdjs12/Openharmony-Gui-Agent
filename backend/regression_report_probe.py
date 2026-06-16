from __future__ import annotations

import subprocess
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def main():
    result = subprocess.run(
        ["python", str(ROOT / "backend" / "regression_report_export.py")],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
        check=True,
    )
    print(result.stdout.strip())


if __name__ == "__main__":
    main()
