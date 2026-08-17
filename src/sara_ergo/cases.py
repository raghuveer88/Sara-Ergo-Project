from __future__ import annotations

import json
import re
from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from typing import Any


PREDICATE_RE = re.compile(r"^[a-z][A-Za-z0-9_]*$")
VARIABLE_RE = re.compile(r"^\?[A-Z][A-Za-z0-9_]*$")
Argument = str | int
FACT_ARITIES = {
    "agent_": 2,
    "death_": 1,
    "end_": 2,
    "marriage_": 1,
    "nonresident_alien_": 1,
    "start_": 2,
}
QUERY_ARITIES = {"s2_b_2_B": 3, "s2_b_2_C": 4}


class CaseFixtureError(ValueError):
    """Raised when a statutory reasoning fixture does not match the expected schema."""


class ExpectedOutcome(str, Enum):
    ENTAILMENT = "entailment"
    CONTRADICTION = "contradiction"


@dataclass(frozen=True)
class SourceReference:
    archive_url: str
    case_file: str
    statute_files: tuple[str, ...]


@dataclass(frozen=True)
class PredicateCall:
    predicate: str
    arguments: tuple[Argument, ...]


@dataclass(frozen=True)
class ReasoningCase:
    case_id: str
    source: SourceReference
    split: str
    facts: tuple[PredicateCall, ...]
    query: PredicateCall
    expected: ExpectedOutcome
    target_predicate: str
    rule_files: tuple[str, ...]
    notes: str


def _mapping(value: Any, field: str, case_id: str) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise CaseFixtureError(f"{case_id}: {field} must be an object")
    return value


def _nonempty_string(value: Any, field: str, case_id: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise CaseFixtureError(f"{case_id}: {field} must be a non-empty string")
    return value


def _string_list(value: Any, field: str, case_id: str) -> tuple[str, ...]:
    if not isinstance(value, list) or not value:
        raise CaseFixtureError(f"{case_id}: {field} must be a non-empty list")
    return tuple(_nonempty_string(item, field, case_id) for item in value)


def _predicate_call(value: Any, field: str, case_id: str, *, variables: bool) -> PredicateCall:
    row = _mapping(value, field, case_id)
    if "predicate" not in row or "arguments" not in row:
        raise CaseFixtureError(f"{case_id}: {field} requires predicate and arguments")
    predicate = _nonempty_string(row["predicate"], f"{field}.predicate", case_id)
    if not PREDICATE_RE.fullmatch(predicate):
        raise CaseFixtureError(f"{case_id}: invalid predicate name {predicate!r}")
    raw_arguments = row["arguments"]
    if not isinstance(raw_arguments, list):
        raise CaseFixtureError(f"{case_id}: {field}.arguments must be a list")

    arguments: list[Argument] = []
    for argument in raw_arguments:
        if isinstance(argument, bool) or not isinstance(argument, (str, int)):
            raise CaseFixtureError(f"{case_id}: {field} arguments must be strings or integers")
        if isinstance(argument, str) and argument.startswith("?"):
            if not variables or not VARIABLE_RE.fullmatch(argument):
                raise CaseFixtureError(f"{case_id}: invalid variable {argument!r} in {field}")
        arguments.append(argument)
    return PredicateCall(predicate, tuple(arguments))


def _parse_case(row: Any, index: int) -> ReasoningCase:
    provisional_id = f"case[{index}]"
    data = _mapping(row, "case", provisional_id)
    required = {
        "case_id",
        "source",
        "split",
        "facts",
        "query",
        "expected",
        "target_predicate",
        "rule_files",
        "notes",
    }
    missing = sorted(required - data.keys())
    if missing:
        raise CaseFixtureError(f"{provisional_id}: missing required fields: {', '.join(missing)}")

    case_id = _nonempty_string(data["case_id"], "case_id", provisional_id)
    source_data = _mapping(data["source"], "source", case_id)
    source_required = {"archive_url", "case_file", "statute_files"}
    source_missing = sorted(source_required - source_data.keys())
    if source_missing:
        raise CaseFixtureError(f"{case_id}: source missing fields: {', '.join(source_missing)}")
    archive_url = _nonempty_string(source_data["archive_url"], "source.archive_url", case_id)
    if not archive_url.startswith("https://"):
        raise CaseFixtureError(f"{case_id}: source.archive_url must use https")
    source = SourceReference(
        archive_url=archive_url,
        case_file=_nonempty_string(source_data["case_file"], "source.case_file", case_id),
        statute_files=_string_list(source_data["statute_files"], "source.statute_files", case_id),
    )

    raw_facts = data["facts"]
    if not isinstance(raw_facts, list) or not raw_facts:
        raise CaseFixtureError(f"{case_id}: facts must be a non-empty list")
    facts = tuple(
        _predicate_call(fact, f"facts[{fact_index}]", case_id, variables=False)
        for fact_index, fact in enumerate(raw_facts)
    )
    for fact in facts:
        expected_arity = FACT_ARITIES.get(fact.predicate)
        if expected_arity is None:
            raise CaseFixtureError(f"{case_id}: unsupported fact predicate {fact.predicate!r}")
        if len(fact.arguments) != expected_arity:
            raise CaseFixtureError(
                f"{case_id}: {fact.predicate} requires {expected_arity} arguments"
            )
    query = _predicate_call(data["query"], "query", case_id, variables=True)
    target = _nonempty_string(data["target_predicate"], "target_predicate", case_id)
    if not PREDICATE_RE.fullmatch(target):
        raise CaseFixtureError(f"{case_id}: invalid target_predicate {target!r}")
    if query.predicate != target:
        raise CaseFixtureError(f"{case_id}: query predicate must equal target_predicate")
    expected_query_arity = QUERY_ARITIES.get(target)
    if expected_query_arity is None:
        raise CaseFixtureError(f"{case_id}: unsupported target_predicate {target!r}")
    if len(query.arguments) != expected_query_arity:
        raise CaseFixtureError(f"{case_id}: {target} requires {expected_query_arity} arguments")
    try:
        expected = ExpectedOutcome(data["expected"])
    except (TypeError, ValueError) as exc:
        valid = ", ".join(outcome.value for outcome in ExpectedOutcome)
        raise CaseFixtureError(f"{case_id}: expected must be one of: {valid}") from exc

    return ReasoningCase(
        case_id=case_id,
        source=source,
        split=_nonempty_string(data["split"], "split", case_id),
        facts=facts,
        query=query,
        expected=expected,
        target_predicate=target,
        rule_files=_string_list(data["rule_files"], "rule_files", case_id),
        notes=_nonempty_string(data["notes"], "notes", case_id),
    )


def load_reasoning_cases(path: str | Path) -> list[ReasoningCase]:
    fixture_path = Path(path)
    try:
        data = json.loads(fixture_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise CaseFixtureError(
            f"Malformed JSON in {fixture_path}: line {exc.lineno}, column {exc.colno}"
        ) from exc
    if not isinstance(data, list) or not data:
        raise CaseFixtureError("reasoning fixture root must be a non-empty list")

    cases = [_parse_case(row, index) for index, row in enumerate(data)]
    seen: set[str] = set()
    for case in cases:
        if case.case_id in seen:
            raise CaseFixtureError(f"Duplicate case_id: {case.case_id}")
        seen.add(case.case_id)
    return cases


def get_reasoning_case(cases: list[ReasoningCase], case_id: str) -> ReasoningCase:
    for case in cases:
        if case.case_id == case_id:
            return case
    raise CaseFixtureError(f"Unknown case_id: {case_id}")
