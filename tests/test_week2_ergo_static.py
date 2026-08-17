import re
from pathlib import Path


ERGO = Path(__file__).parents[1] / "ergo" / "section2_marital_status.ergo"


def test_selected_statutory_predicates_are_present_once():
    text = ERGO.read_text(encoding="utf-8")
    for predicate in ("s2_b_2_B", "s2_b_2_C"):
        assert len(re.findall(rf"(?m)^{predicate}\(", text)) == 1


def test_absence_checks_use_explicit_not_exists_semantics():
    text = ERGO.read_text(encoding="utf-8")
    assert r"\naf exists(?Start)^(start_(?Event, ?Start))" in text
    assert r"\naf exists(?End)^(end_(?Event, ?End))" in text
    assert r"\naf s2_b_2_B(?Taxp, ?Spouse, ?Taxy)" in text
