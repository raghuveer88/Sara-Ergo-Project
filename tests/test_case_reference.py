from dataclasses import replace
from pathlib import Path

from sara_ergo.case_reference import ReferenceEvaluator, evaluate_reasoning_case
from sara_ergo.case_validation import validate_reasoning_cases
from sara_ergo.cases import ExpectedOutcome, get_reasoning_case, load_reasoning_cases


ROOT = Path(__file__).parents[1]
FIXTURES = ROOT / "fixtures" / "section2_marital_status_cases.json"


def test_positive_and_negative_cases_match_authoritative_labels():
    cases = load_reasoning_cases(FIXTURES)
    observed = {case.case_id: evaluate_reasoning_case(case) for case in cases}
    assert observed == {
        "s2_b_2_B_pos": True,
        "s2_b_2_B_neg": False,
        "s2_b_2_C_pos": True,
        "s2_b_2_C_neg": False,
    }


def test_nonresident_alien_dependency_blocks_subsection_c():
    cases = load_reasoning_cases(FIXTURES)
    negative = get_reasoning_case(cases, "s2_b_2_C_neg")
    evaluator = ReferenceEvaluator(negative)
    assert ("bob", "alice", 2014) in evaluator.section_2_b_2_B(2014)
    assert evaluator.section_2_b_2_C(2014) == set()


def test_case_validation_is_deterministic_and_reports_no_engine_execution():
    rows = validate_reasoning_cases(load_reasoning_cases(FIXTURES), ROOT)
    assert len(rows) == 4
    assert all(row.passed and row.discrepancy == "match" for row in rows)
    assert {row.execution_mode for row in rows} == {"python_reference"}
    assert {row.engine_status for row in rows} == {"not_executed"}


def test_missing_rule_file_is_classified(tmp_path):
    rows = validate_reasoning_cases(load_reasoning_cases(FIXTURES), tmp_path)
    assert all(not row.passed for row in rows)
    assert {row.discrepancy for row in rows} == {"missing_rule_file"}


def test_wrong_entailment_and_contradiction_are_classified():
    cases = load_reasoning_cases(FIXTURES)
    positive = get_reasoning_case(cases, "s2_b_2_B_pos")
    negative = get_reasoning_case(cases, "s2_b_2_B_neg")
    rows = validate_reasoning_cases(
        [
            replace(positive, expected=ExpectedOutcome.CONTRADICTION),
            replace(negative, expected=ExpectedOutcome.ENTAILMENT),
        ],
        ROOT,
    )
    assert [row.discrepancy for row in rows] == ["wrong_entailment", "wrong_contradiction"]
