from __future__ import annotations

import argparse
from pathlib import Path

from .ergo_render import write_query
from .fixtures import load_cases
from .section1 import FilingStatus, bracket_for, calculate_tax
from .validation import validate_cases, write_report


def _status(value: str) -> FilingStatus:
    try:
        return FilingStatus(value)
    except ValueError as exc:
        valid = ", ".join(s.value for s in FilingStatus)
        raise argparse.ArgumentTypeError(f"status must be one of: {valid}") from exc


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="sara-ergo",
        description="SARA -> ErgoAI week-one migration utilities",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    oracle = sub.add_parser("oracle", help="Calculate Section 1 tax with the Python parity oracle")
    oracle.add_argument("--status", type=_status, required=True)
    oracle.add_argument("--income", type=int, required=True)

    render = sub.add_parser("render-query", help="Render one ErgoAI regression query")
    render.add_argument("--status", type=_status, required=True)
    render.add_argument("--income", type=int, required=True)
    render.add_argument("--output", type=Path, required=True)
    render.add_argument("--include-path", default="ergo/section1_tax_brackets.ergo")

    validate = sub.add_parser("validate-fixtures", help="Validate fixture expectations")
    validate.add_argument("--fixtures", type=Path, default=Path("fixtures/section1_cases.json"))
    validate.add_argument("--report", type=Path, default=Path("reports/section1_validation.json"))

    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    if args.command == "oracle":
        bracket = bracket_for(args.status, args.income)
        tax = calculate_tax(args.status, args.income)
        print(f"filing_status={args.status.value}")
        print(f"taxable_income={args.income}")
        print(f"ergo_predicate={bracket.ergo_predicate}")
        print(f"tax={tax}")
        return 0

    if args.command == "render-query":
        path = write_query(args.output, args.status, args.income, args.include_path)
        print(path)
        return 0

    if args.command == "validate-fixtures":
        rows = validate_cases(load_cases(args.fixtures))
        path = write_report(rows, args.report)
        failed = [row for row in rows if not row.passed]
        print(f"validated={len(rows)} passed={len(rows)-len(failed)} failed={len(failed)}")
        print(path)
        return 1 if failed else 0

    raise AssertionError("unreachable")


if __name__ == "__main__":
    raise SystemExit(main())
