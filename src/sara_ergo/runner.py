from __future__ import annotations

import os
import shlex
import subprocess
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class RunResult:
    command: tuple[str, ...]
    status: str
    returncode: int | None
    stdout: str
    stderr: str


def run_engine(command_template: str, query_file: str | Path, timeout: int = 30) -> RunResult:
    """
    Run an ErgoAI command supplied by the developer.

    The template must contain {file}; the package intentionally does not assume
    a launcher name or installation layout.
    """
    if not command_template.strip():
        raise ValueError("command_template must not be empty")
    if "{file}" not in command_template:
        raise ValueError("command_template must contain {file}")
    if timeout <= 0:
        raise ValueError("timeout must be positive")

    try:
        rendered = command_template.format(file=str(Path(query_file).resolve()))
    except (IndexError, KeyError, ValueError) as exc:
        raise ValueError(f"invalid command_template: {exc}") from exc
    try:
        parts = shlex.split(rendered, posix=os.name != "nt")
        if os.name == "nt":
            parts = [
                part[1:-1]
                if len(part) >= 2 and part[0] == part[-1] and part[0] in {'"', "'"}
                else part
                for part in parts
            ]
        argv = tuple(parts)
    except ValueError as exc:
        raise ValueError(f"invalid command_template quoting: {exc}") from exc
    if not argv:
        raise ValueError("command_template produced an empty command")

    try:
        proc = subprocess.run(
            argv,
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False,
        )
    except FileNotFoundError as exc:
        return RunResult(argv, "executable_not_found", None, "", str(exc))
    except subprocess.TimeoutExpired as exc:
        stdout = exc.stdout.decode() if isinstance(exc.stdout, bytes) else (exc.stdout or "")
        stderr = exc.stderr.decode() if isinstance(exc.stderr, bytes) else (exc.stderr or "")
        return RunResult(argv, "timeout", None, stdout, stderr)

    status = "success" if proc.returncode == 0 else "nonzero_exit"
    return RunResult(argv, status, proc.returncode, proc.stdout, proc.stderr)
