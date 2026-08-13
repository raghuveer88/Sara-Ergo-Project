from sara_ergo.ergo_render import render_query
from sara_ergo.section1 import FilingStatus


def test_rendered_query_targets_selected_bracket():
    text = render_query(FilingStatus.MARRIED_JOINT, 95129)
    assert "s1_a_iii(95129, ?Tax)" in text
    assert "writeln('SARA_ERGO_TAX')@\\io" in text
    assert text.startswith('#include "ergo/section1_tax_brackets.ergo"')
