from __future__ import annotations

import json
import re
from dataclasses import asdict, dataclass
from pathlib import Path

from .case_reference import SUPPORTED_TARGETS, evaluate_reasoning_case
from .cases import ExpectedOutcome, ReasoningCase


@dataclass(frozen=True)
class CaseValidationRow:
    case_id: str
    expected: str
    observed: str | None
    passed: bool
    source: str
    split: str
    target_predicate: str
    execution_mode: str
    engine_status: str
    discrepancy: str


def _predicate_is_present(case: ReasoningCase, repo_root: Path) -> tuple[bool, str | None]:
    for rule_file in case.rule_files:
        path = repo_root / rule_file
        if not path.is_file():
            return False, "missing_rule_file"
    for rule_file in case.rule_files:
        path = repo_root / rule_file
        text = path.read_text(encoding="utf-8")
        if re.search(rf"(?m)^{re.escape(case.target_predicate)}\(", text):
            return True, None
    return False, "missing_predicate"


def validate_reasoning_cases(
    cases: list[ReasoningCase], repo_root: str | Path = "."
) -> list[CaseValidationRow]:
    root = Path(repo_root)
    rows: list[CaseValidationRow] = []
    for case in cases:
        present, static_error = _predicate_is_present(case, root)
        if not present:
            rows.append(
                CaseValidationRow(
                    case_id=case.case_id,
                    expected=case.expected.value,
                    observed=None,
                    passed=False,
                    source=case.source.case_file,
                    split=case.split,
                    target_predicate=case.target_predicate,
                    execution_mode="static_validation",
                    engine_status="not_executed",
                    discrepancy=static_error or "missing_predicate",
                )
            )
            continue
        if case.target_predicate not in SUPPORTED_TARGETS:
            rows.append(
                CaseValidationRow(
                    case_id=case.case_id,
                    expected=case.expected.value,
                    observed=None,
                    passed=False,
                    source=case.source.case_file,
                    split=case.split,
                    target_predicate=case.target_predicate,
                    execution_mode="python_reference",
                    engine_status="not_executed",
                    discrepancy="missing_predicate",
                )
            )
            continue

        entailed = evaluate_reasoning_case(case)
        observed = (
            ExpectedOutcome.ENTAILMENT if entailed else ExpectedOutcome.CONTRADICTION
        )
        passed = observed is case.expected
        if passed:
            discrepancy = "match"
        elif observed is ExpectedOutcome.ENTAILMENT:
            discrepancy = "wrong_entailment"
        else:
            discrepancy = "wrong_contradiction"
        rows.append(
            CaseValidationRow(
                case_id=case.case_id,
                expected=case.expected.value,
                observed=observed.value,
                passed=passed,
                source=case.source.case_file,
                split=case.split,
                target_predicate=case.target_predicate,
                execution_mode="python_reference",
                engine_status="not_executed",
                discrepancy=discrepancy,
            )
        )
    return rows


def write_case_report(rows: list[CaseValidationRow], output: str | Path) -> Path:
    path = Path(output)
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "execution_mode": "python_reference",
        "ergoai_execution": "not_executed",
        "total": len(rows),
        "passed": sum(row.passed for row in rows),
        "failed": sum(not row.passed for row in rows),
        "cases": [asdict(row) for row in rows],
    }
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    return path
