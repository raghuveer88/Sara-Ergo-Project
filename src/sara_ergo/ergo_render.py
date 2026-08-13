from __future__ import annotations

from pathlib import Path

from .section1 import FilingStatus, bracket_for


def render_query(
    status: FilingStatus,
    taxable_income: int,
    include_path: str = "ergo/section1_tax_brackets.ergo",
) -> str:
    bracket = bracket_for(status, taxable_income)
    predicate = bracket.ergo_predicate
    return (
        f'#include "{include_path}"\n\n'
        "// Generated regression query\n"
        f"?- {predicate}({taxable_income}, ?Tax), "
        "writeln('SARA_ERGO_TAX')@\\io, writeln(?Tax)@\\io.\n"
    )


def write_query(
    output: str | Path,
    status: FilingStatus,
    taxable_income: int,
    include_path: str = "ergo/section1_tax_brackets.ergo",
) -> Path:
    path = Path(output)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(render_query(status, taxable_income, include_path), encoding="utf-8")
    return path
