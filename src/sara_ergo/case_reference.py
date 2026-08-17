from __future__ import annotations

from collections import defaultdict
from collections.abc import Iterable

from .cases import Argument, PredicateCall, ReasoningCase


SUPPORTED_TARGETS = frozenset({"s2_b_2_B", "s2_b_2_C"})


class ReferenceEvaluator:
    """Deterministic evaluator for the selected SARA §2(b)(2)(B)-(C) slice."""

    def __init__(self, case: ReasoningCase) -> None:
        facts: dict[str, set[tuple[Argument, ...]]] = defaultdict(set)
        for fact in case.facts:
            facts[fact.predicate].add(fact.arguments)
        self.facts = facts

    def _agents(self, event: Argument) -> set[Argument]:
        return {args[1] for args in self.facts["agent_"] if len(args) == 2 and args[0] == event}

    def _dates(self, predicate: str, event: Argument) -> list[int]:
        return [
            args[1]
            for args in self.facts[predicate]
            if len(args) == 2 and args[0] == event and isinstance(args[1], int)
        ]

    def section_2_b_2_B(self, year: int) -> set[tuple[Argument, ...]]:
        first_day = year * 10000 + 101
        last_day = year * 10000 + 1231
        results: set[tuple[Argument, ...]] = set()
        for (marriage,) in self.facts["marriage_"]:
            spouses = self._agents(marriage)
            for taxpayer in spouses:
                for spouse in spouses - {taxpayer}:
                    for (nra_event,) in self.facts["nonresident_alien_"]:
                        if spouse not in self._agents(nra_event):
                            continue
                        starts = self._dates("start_", nra_event)
                        ends = self._dates("end_", nra_event)
                        starts_by_year_end = not starts or any(day <= last_day for day in starts)
                        ends_after_year_start = not ends or any(first_day <= day for day in ends)
                        if starts_by_year_end and ends_after_year_start:
                            results.add((taxpayer, spouse, year))
        return results

    def section_2_b_2_C(self, year: int) -> set[tuple[Argument, ...]]:
        first_day = year * 10000 + 101
        last_day = year * 10000 + 1231
        subsection_b = self.section_2_b_2_B(year)
        results: set[tuple[Argument, ...]] = set()
        for (marriage,) in self.facts["marriage_"]:
            spouses = self._agents(marriage)
            marriage_ends = self._dates("end_", marriage)
            for taxpayer in spouses:
                for spouse in spouses - {taxpayer}:
                    if (taxpayer, spouse, year) in subsection_b:
                        continue
                    for (death,) in self.facts["death_"]:
                        if spouse not in self._agents(death):
                            continue
                        for death_day in self._dates("start_", death):
                            marriage_continues = not marriage_ends or any(
                                death_day <= end_day for end_day in marriage_ends
                            )
                            if marriage_continues and first_day <= death_day <= last_day:
                                results.add((taxpayer, marriage, spouse, year))
        return results

    def evaluate(self, query: PredicateCall) -> bool:
        if not query.arguments or not isinstance(query.arguments[-1], int):
            raise ValueError("the selected reference predicates require a ground integer tax year")
        year = query.arguments[-1]
        if query.predicate == "s2_b_2_B":
            candidates = self.section_2_b_2_B(year)
        elif query.predicate == "s2_b_2_C":
            candidates = self.section_2_b_2_C(year)
        else:
            raise KeyError(f"Unsupported reference predicate: {query.predicate}")
        return any(_matches(query.arguments, candidate) for candidate in candidates)


def _matches(pattern: Iterable[Argument], candidate: tuple[Argument, ...]) -> bool:
    pattern_values = tuple(pattern)
    if len(pattern_values) != len(candidate):
        return False
    bindings: dict[str, Argument] = {}
    for expected, actual in zip(pattern_values, candidate, strict=True):
        if isinstance(expected, str) and expected.startswith("?"):
            if expected in bindings and bindings[expected] != actual:
                return False
            bindings[expected] = actual
        elif expected != actual:
            return False
    return True


def evaluate_reasoning_case(case: ReasoningCase) -> bool:
    return ReferenceEvaluator(case).evaluate(case.query)
