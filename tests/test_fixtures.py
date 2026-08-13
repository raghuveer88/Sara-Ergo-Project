from pathlib import Path

from sara_ergo.fixtures import load_cases
from sara_ergo.validation import validate_cases

FIXTURES = Path(__file__).parents[1] / "fixtures" / "section1_cases.json"


def test_all_committed_fixtures_match_oracle():
    rows = validate_cases(load_cases(FIXTURES))
    assert rows
    assert all(row.passed for row in rows)


def test_fixture_ids_are_unique():
    cases = load_cases(FIXTURES)
    assert len({case.case_id for case in cases}) == len(cases)
