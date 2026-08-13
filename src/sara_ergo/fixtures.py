from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from .section1 import FilingStatus


@dataclass(frozen=True)
class Section1Case:
    case_id: str
    filing_status: FilingStatus
    taxable_income: int
    expected_tax: int
    source_note: str = ""


def load_cases(path: str | Path) -> list[Section1Case]:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    cases: list[Section1Case] = []
    seen: set[str] = set()

    for row in data:
        case_id = row["case_id"]
        if case_id in seen:
            raise ValueError(f"Duplicate case_id: {case_id}")
        seen.add(case_id)
        cases.append(
            Section1Case(
                case_id=case_id,
                filing_status=FilingStatus(row["filing_status"]),
                taxable_income=int(row["taxable_income"]),
                expected_tax=int(row["expected_tax"]),
                source_note=row.get("source_note", ""),
            )
        )
    return cases
