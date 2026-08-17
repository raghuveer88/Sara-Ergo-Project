import json
from pathlib import Path

import pytest

from sara_ergo.cases import CaseFixtureError, ExpectedOutcome, load_reasoning_cases


ROOT = Path(__file__).parents[1]
FIXTURES = ROOT / "fixtures" / "section2_marital_status_cases.json"


def _fixture_data():
    return json.loads(FIXTURES.read_text(encoding="utf-8"))


def test_loads_authoritative_reasoning_cases_with_unique_ids_and_provenance():
    cases = load_reasoning_cases(FIXTURES)
    assert len(cases) == 4
    assert len({case.case_id for case in cases}) == len(cases)
    assert {case.expected for case in cases} == {
        ExpectedOutcome.ENTAILMENT,
        ExpectedOutcome.CONTRADICTION,
    }
    for case in cases:
        assert case.source.archive_url == "https://nlp.jhu.edu/law/sara/sara.tar.gz"
        assert case.source.case_file.startswith("cases/")
        assert "statutes/prolog/section2.pl" in case.source.statute_files
        assert case.split == "train"


def test_malformed_json_has_clear_error(tmp_path):
    path = tmp_path / "bad.json"
    path.write_text("[{", encoding="utf-8")
    with pytest.raises(CaseFixtureError, match="Malformed JSON"):
        load_reasoning_cases(path)


def test_duplicate_ids_rejected(tmp_path):
    data = _fixture_data()
    data[1]["case_id"] = data[0]["case_id"]
    path = tmp_path / "duplicate.json"
    path.write_text(json.dumps(data), encoding="utf-8")
    with pytest.raises(CaseFixtureError, match="Duplicate case_id"):
        load_reasoning_cases(path)


def test_missing_required_field_rejected(tmp_path):
    data = _fixture_data()
    del data[0]["query"]
    path = tmp_path / "missing.json"
    path.write_text(json.dumps(data), encoding="utf-8")
    with pytest.raises(CaseFixtureError, match="missing required fields: query"):
        load_reasoning_cases(path)


def test_invalid_expected_label_rejected(tmp_path):
    data = _fixture_data()
    data[0]["expected"] = "unknown"
    path = tmp_path / "label.json"
    path.write_text(json.dumps(data), encoding="utf-8")
    with pytest.raises(CaseFixtureError, match="expected must be one of"):
        load_reasoning_cases(path)


def test_missing_provenance_rejected(tmp_path):
    data = _fixture_data()
    del data[0]["source"]["case_file"]
    path = tmp_path / "source.json"
    path.write_text(json.dumps(data), encoding="utf-8")
    with pytest.raises(CaseFixtureError, match="source missing fields: case_file"):
        load_reasoning_cases(path)


def test_invalid_fact_arity_rejected(tmp_path):
    data = _fixture_data()
    data[0]["facts"][0]["arguments"].append("extra")
    path = tmp_path / "arity.json"
    path.write_text(json.dumps(data), encoding="utf-8")
    with pytest.raises(CaseFixtureError, match="marriage_ requires 1 arguments"):
        load_reasoning_cases(path)
