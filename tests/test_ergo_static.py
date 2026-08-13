import re
from pathlib import Path

from sara_ergo.section1 import BRACKETS

ERGO = Path(__file__).parents[1] / "ergo" / "section1_tax_brackets.ergo"


def test_every_expected_predicate_is_present_once():
    text = ERGO.read_text(encoding="utf-8")
    expected = {
        b.ergo_predicate
        for status_brackets in BRACKETS.values()
        for b in status_brackets
    }
    for predicate in expected:
        matches = re.findall(
            rf"(?m)^{re.escape(predicate)}\(\?Taxable_income, \?Tax\) :-$",
            text,
        )
        assert len(matches) == 1, predicate


def test_ergo_file_uses_ergo_syntax():
    text = ERGO.read_text(encoding="utf-8")
    assert "?Taxable_income" in text
    assert r"\is" in text
    assert "round(" in text
