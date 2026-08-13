from __future__ import annotations

import shlex
import subprocess
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class RunResult:
    command: tuple[str, ...]
    returncode: int
    stdout: str
    stderr: str


def run_engine(command_template: str, query_file: str | Path, timeout: int = 30) -> RunResult:
    """
    Run an ErgoAI command supplied by the developer.

    The template must contain {file}; the package intentionally does not assume
    a launcher name or installation layout.
    """
    if "{file}" not in command_template:
        raise ValueError("command_template must contain {file}")

    rendered = command_template.format(file=str(Path(query_file).resolve()))
    argv = tuple(shlex.split(rendered))
    proc = subprocess.run(argv, capture_output=True, text=True, timeout=timeout, check=False)
    return RunResult(argv, proc.returncode, proc.stdout, proc.stderr)
