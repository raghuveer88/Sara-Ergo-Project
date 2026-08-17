from pathlib import Path

from sara_ergo.case_render import render_case_program
from sara_ergo.cases import get_reasoning_case, load_reasoning_cases


ROOT = Path(__file__).parents[1]
FIXTURES = ROOT / "fixtures" / "section2_marital_status_cases.json"


def test_entailment_program_includes_rules_facts_and_expected_query():
    case = get_reasoning_case(load_reasoning_cases(FIXTURES), "s2_b_2_C_pos")
    program = render_case_program(case)
    assert program.startswith('#include "ergo/section2_marital_status.ergo"')
    assert "marriage_(alice_and_bob)." in program
    assert "start_(alice_dies, 20140709)." in program
    assert "?- s2_b_2_C(bob, ?Marriage, ?Spouse, 2014)" in program


def test_contradiction_program_uses_not_exists_default_negation():
    case = get_reasoning_case(load_reasoning_cases(FIXTURES), "s2_b_2_C_neg")
    program = render_case_program(case)
    assert (
        r"?- \naf exists(?Marriage, ?Spouse)^(s2_b_2_C(bob, ?Marriage, ?Spouse, 2014))"
        in program
    )
    assert r"\neg s2_b_2_C" not in program
