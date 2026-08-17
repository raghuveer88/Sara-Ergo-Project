from __future__ import annotations

import argparse
from pathlib import Path
import sys

from .case_render import render_case_program, write_case_program
from .case_validation import validate_reasoning_cases, write_case_report
from .cases import get_reasoning_case, load_reasoning_cases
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
        description="SARA -> ErgoAI migration and regression-validation utilities",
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

    validate_cases_parser = sub.add_parser(
        "validate-cases", help="Validate the Section 2 statutory reasoning cases"
    )
    validate_cases_parser.add_argument(
        "--fixtures",
        type=Path,
        default=Path("fixtures/section2_marital_status_cases.json"),
    )
    validate_cases_parser.add_argument(
        "--report", type=Path, default=Path("reports/section2_case_validation.json")
    )
    validate_cases_parser.add_argument("--repo-root", type=Path, default=Path("."))

    render_case = sub.add_parser(
        "render-case-query", help="Render a complete ErgoAI program for one reasoning case"
    )
    render_case.add_argument("--case-id", required=True)
    render_case.add_argument(
        "--fixtures",
        type=Path,
        default=Path("fixtures/section2_marital_status_cases.json"),
    )
    render_case.add_argument("--output", type=Path)
    render_case.add_argument("--repo-root", type=Path, default=Path("."))

    validate_all = sub.add_parser(
        "validate-all", help="Run both Section 1 and case-level validation"
    )
    validate_all.add_argument(
        "--section1-fixtures", type=Path, default=Path("fixtures/section1_cases.json")
    )
    validate_all.add_argument(
        "--section1-report", type=Path, default=Path("reports/section1_validation.json")
    )
    validate_all.add_argument(
        "--case-fixtures",
        type=Path,
        default=Path("fixtures/section2_marital_status_cases.json"),
    )
    validate_all.add_argument(
        "--case-report", type=Path, default=Path("reports/section2_case_validation.json")
    )
    validate_all.add_argument("--repo-root", type=Path, default=Path("."))

    return parser


def _validate_section1(fixtures: Path, report: Path) -> tuple[int, int]:
    rows = validate_cases(load_cases(fixtures))
    write_report(rows, report)
    return len(rows), sum(row.passed for row in rows)


def _validate_reasoning(fixtures: Path, report: Path, repo_root: Path) -> tuple[int, int]:
    rows = validate_reasoning_cases(load_reasoning_cases(fixtures), repo_root)
    write_case_report(rows, report)
    return len(rows), sum(row.passed for row in rows)


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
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
            total, passed = _validate_section1(args.fixtures, args.report)
            print(f"validated={total} passed={passed} failed={total-passed}")
            print(args.report)
            return 0 if total == passed else 1

        if args.command == "validate-cases":
            total, passed = _validate_reasoning(args.fixtures, args.report, args.repo_root)
            print(f"validated={total} passed={passed} failed={total-passed}")
            print(args.report)
            return 0 if total == passed else 1

        if args.command == "render-case-query":
            case = get_reasoning_case(load_reasoning_cases(args.fixtures), args.case_id)
            missing = [
                rule_file
                for rule_file in case.rule_files
                if not (args.repo_root / rule_file).is_file()
            ]
            if missing:
                raise FileNotFoundError(f"Missing rule file: {missing[0]}")
            if args.output:
                print(write_case_program(case, args.output))
            else:
                print(render_case_program(case), end="")
            return 0

        if args.command == "validate-all":
            section1_total, section1_passed = _validate_section1(
                args.section1_fixtures, args.section1_report
            )
            case_total, case_passed = _validate_reasoning(
                args.case_fixtures, args.case_report, args.repo_root
            )
            print(
                f"section1: validated={section1_total} passed={section1_passed} "
                f"failed={section1_total-section1_passed}"
            )
            print(
                f"section2: validated={case_total} passed={case_passed} "
                f"failed={case_total-case_passed}"
            )
            print(
                f"all: validated={section1_total+case_total} "
                f"passed={section1_passed+case_passed} "
                f"failed={(section1_total-section1_passed)+(case_total-case_passed)}"
            )
            return 0 if section1_total == section1_passed and case_total == case_passed else 1
    except (OSError, ValueError, KeyError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    raise AssertionError("unreachable")


if __name__ == "__main__":
    raise SystemExit(main())
