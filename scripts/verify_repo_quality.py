"""Run local pre-PR quality checks (Python compileall, ruff lint, pytest)."""

from __future__ import annotations

import subprocess
import sys


def run_step(label: str, cmd: list[str]) -> None:
    print(f"==> {label}")
    res = subprocess.run(cmd, check=False)
    if res.returncode != 0:
        sys.exit(res.returncode)


def main() -> None:
    run_step("Bytecode compile check", [sys.executable, "-m", "compileall", "-q", "backend", "ai_engine", "scripts"])
    run_step("Ruff lint check", ["ruff", "check", "backend", "ai_engine", "scripts", "tests"])
    run_step("Pytest suite", ["pytest", "-q"])
    print("All local Python quality checks passed.")


if __name__ == "__main__":
    main()
