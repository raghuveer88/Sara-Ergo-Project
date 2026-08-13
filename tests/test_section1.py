import pytest

from sara_ergo.section1 import BRACKETS, FilingStatus, bracket_for, calculate_tax


def test_public_sara_example_s1_a_2_iii_pos():
    assert calculate_tax(FilingStatus.MARRIED_JOINT, 95129) == 22018
    assert bracket_for(FilingStatus.MARRIED_JOINT, 95129).ergo_predicate == "s1_a_iii"


@pytest.mark.parametrize("status", list(FilingStatus))
def test_every_status_has_five_brackets(status):
    assert len(BRACKETS[status]) == 5


@pytest.mark.parametrize(
    ("status", "income", "predicate"),
    [
        (FilingStatus.MARRIED_JOINT, 36900, "s1_a_i"),
        (FilingStatus.MARRIED_JOINT, 36901, "s1_a_ii"),
        (FilingStatus.HEAD_OF_HOUSEHOLD, 76400, "s1_b_ii"),
        (FilingStatus.HEAD_OF_HOUSEHOLD, 76401, "s1_b_iii"),
        (FilingStatus.SINGLE, 115000, "s1_c_iii"),
        (FilingStatus.SINGLE, 115001, "s1_c_iv"),
        (FilingStatus.MARRIED_SEPARATE, 125000, "s1_d_iv"),
        (FilingStatus.MARRIED_SEPARATE, 125001, "s1_d_v"),
    ],
)
def test_boundary_selects_expected_bracket(status, income, predicate):
    assert bracket_for(status, income).ergo_predicate == predicate


def test_negative_taxable_income_rejected():
    with pytest.raises(ValueError):
        calculate_tax(FilingStatus.SINGLE, -1)
