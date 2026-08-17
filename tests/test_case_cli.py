from pathlib import Path

from sara_ergo.cli import main


ROOT = Path(__file__).parents[1]
FIXTURES = ROOT / "fixtures" / "section2_marital_status_cases.json"


def test_validate_cases_command(tmp_path, capsys):
    report = tmp_path / "cases.json"
    result = main(
        [
            "validate-cases",
            "--fixtures",
            str(FIXTURES),
            "--report",
            str(report),
            "--repo-root",
            str(ROOT),
        ]
    )
    assert result == 0
    assert "validated=4 passed=4 failed=0" in capsys.readouterr().out
    assert report.is_file()


def test_render_case_query_command(tmp_path):
    output = tmp_path / "case.ergo"
    result = main(
        [
            "render-case-query",
            "--case-id",
            "s2_b_2_C_neg",
            "--fixtures",
            str(FIXTURES),
            "--repo-root",
            str(ROOT),
            "--output",
            str(output),
        ]
    )
    assert result == 0
    assert r"\naf exists(?Marriage, ?Spouse)" in output.read_text(encoding="utf-8")


def test_invalid_case_id_returns_nonzero(capsys):
    result = main(
        [
            "render-case-query",
            "--case-id",
            "not_a_case",
            "--fixtures",
            str(FIXTURES),
            "--repo-root",
            str(ROOT),
        ]
    )
    assert result == 2
    assert "Unknown case_id" in capsys.readouterr().err


def test_missing_fixture_file_returns_nonzero(tmp_path, capsys):
    result = main(
        [
            "validate-cases",
            "--fixtures",
            str(tmp_path / "missing.json"),
            "--report",
            str(tmp_path / "report.json"),
            "--repo-root",
            str(ROOT),
        ]
    )
    assert result == 2
    assert "missing.json" in capsys.readouterr().err


def test_validate_all_runs_arithmetic_and_section2(tmp_path, capsys):
    result = main(
        [
            "validate-all",
            "--section1-fixtures",
            str(ROOT / "fixtures" / "section1_cases.json"),
            "--section1-report",
            str(tmp_path / "section1.json"),
            "--case-fixtures",
            str(FIXTURES),
            "--case-report",
            str(tmp_path / "section2.json"),
            "--repo-root",
            str(ROOT),
        ]
    )
    assert result == 0
    output = capsys.readouterr().out
    assert "section1: validated=53 passed=53 failed=0" in output
    assert "section2: validated=4 passed=4 failed=0" in output
    assert "all: validated=57 passed=57 failed=0" in output
