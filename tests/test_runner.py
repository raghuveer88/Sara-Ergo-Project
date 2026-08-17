import subprocess
from pathlib import Path
from types import SimpleNamespace

import pytest

from sara_ergo.runner import run_engine


def test_runner_success(monkeypatch, tmp_path):
    monkeypatch.setattr(
        subprocess,
        "run",
        lambda *args, **kwargs: SimpleNamespace(returncode=0, stdout="ok", stderr=""),
    )
    result = run_engine("ergo {file}", tmp_path / "query.ergo")
    assert result.status == "success"
    assert result.returncode == 0
    assert result.stdout == "ok"


def test_runner_executable_not_found(monkeypatch, tmp_path):
    def missing(*args, **kwargs):
        raise FileNotFoundError("missing engine")

    monkeypatch.setattr(subprocess, "run", missing)
    result = run_engine("missing-ergo {file}", tmp_path / "query.ergo")
    assert result.status == "executable_not_found"
    assert result.returncode is None
    assert "missing engine" in result.stderr


def test_runner_timeout(monkeypatch, tmp_path):
    def timeout(*args, **kwargs):
        raise subprocess.TimeoutExpired(args[0], 1, output="partial", stderr="slow")

    monkeypatch.setattr(subprocess, "run", timeout)
    result = run_engine("ergo {file}", tmp_path / "query.ergo", timeout=1)
    assert result.status == "timeout"
    assert result.stdout == "partial"
    assert result.stderr == "slow"


def test_runner_nonzero_exit(monkeypatch, tmp_path):
    monkeypatch.setattr(
        subprocess,
        "run",
        lambda *args, **kwargs: SimpleNamespace(returncode=7, stdout="", stderr="bad rule"),
    )
    result = run_engine("ergo {file}", tmp_path / "query.ergo")
    assert result.status == "nonzero_exit"
    assert result.returncode == 7
    assert result.stderr == "bad rule"


@pytest.mark.parametrize("template", ["ergo", "", "ergo {unknown} {file}", 'ergo "{file}'])
def test_runner_rejects_invalid_templates(template, tmp_path):
    with pytest.raises(ValueError):
        run_engine(template, Path(tmp_path) / "query.ergo")
