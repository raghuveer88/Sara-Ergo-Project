from __future__ import annotations

from dataclasses import asdict, dataclass
from pathlib import Path
import json

from .fixtures import Section1Case
from .section1 import calculate_tax


@dataclass(frozen=True)
class ValidationRow:
    case_id: str
    expected_tax: int
    oracle_tax: int
    passed: bool
    filing_status: str
    taxable_income: int


def validate_cases(cases: list[Section1Case]) -> list[ValidationRow]:
    rows: list[ValidationRow] = []
    for case in cases:
        actual = calculate_tax(case.filing_status, case.taxable_income)
        rows.append(
            ValidationRow(
                case_id=case.case_id,
                expected_tax=case.expected_tax,
                oracle_tax=actual,
                passed=(actual == case.expected_tax),
                filing_status=case.filing_status.value,
                taxable_income=case.taxable_income,
            )
        )
    return rows


def write_report(rows: list[ValidationRow], output: str | Path) -> Path:
    path = Path(output)
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "total": len(rows),
        "passed": sum(row.passed for row in rows),
        "failed": sum(not row.passed for row in rows),
        "cases": [asdict(row) for row in rows],
    }
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    return path
