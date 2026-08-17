from __future__ import annotations

import json
import re
from pathlib import Path

from .cases import Argument, ExpectedOutcome, PredicateCall, ReasoningCase


ATOM_RE = re.compile(r"^[a-z][A-Za-z0-9_]*$")


def render_argument(argument: Argument) -> str:
    if isinstance(argument, int):
        return str(argument)
    if argument.startswith("?") or ATOM_RE.fullmatch(argument):
        return argument
    return json.dumps(argument, ensure_ascii=False)


def render_call(call: PredicateCall) -> str:
    arguments = ", ".join(render_argument(argument) for argument in call.arguments)
    return f"{call.predicate}({arguments})"


def render_case_program(case: ReasoningCase) -> str:
    includes = "".join(f'#include "{rule_file}"\n' for rule_file in case.rule_files)
    facts = "\n".join(f"{render_call(fact)}." for fact in case.facts)
    goal = render_call(case.query)
    if case.expected is ExpectedOutcome.CONTRADICTION:
        variables = tuple(
            dict.fromkeys(
                argument
                for argument in case.query.arguments
                if isinstance(argument, str) and argument.startswith("?")
            )
        )
        if variables:
            goal = f"\\naf exists({', '.join(variables)})^({goal})"
        else:
            goal = f"\\naf {goal}"
    return (
        f"{includes}\n"
        f"// Generated from SARA {case.source.case_file}\n"
        f"// Expected authoritative label: {case.expected.value}\n"
        f"{facts}\n\n"
        f"?- {goal}, writeln('SARA_ERGO_CASE_MATCH')@\\io.\n"
    )


def write_case_program(case: ReasoningCase, output: str | Path) -> Path:
    path = Path(output)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(render_case_program(case), encoding="utf-8")
    return path
