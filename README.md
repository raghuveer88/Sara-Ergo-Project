# SARA → ErgoAI: Week 1 Migration Slice

This ZIP contains a realistic one-week code contribution for the SARA statutory
reasoning project: a first ErgoAI conversion slice plus a regression-validation
harness.

## Scope

The executable migration target is **SARA §1 tax-bracket arithmetic**. Those 20
helper rules are a useful first step because they can be checked exactly before
moving into more difficult logic involving legal exceptions, section
cross-references, temporal constraints, negation, and event-role predicates.

```text
SARA_ErgoAI_Week1/
├── ergo/section1_tax_brackets.ergo
├── fixtures/section1_cases.json
├── src/sara_ergo/
├── tests/
├── docs/PROLOG_TO_ERGO_MAPPING.md
├── reports/
├── WEEKLY_PROGRESS.md
└── pyproject.toml
```

## Setup

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate

python -m pip install -e ".[dev]"
```

## Tests

```bash
python -m pytest -q
```

The suite checks:

- the public SARA `s1_a_2_iii_pos` value (`95129 -> 22018`);
- boundary behavior around every bracket edge;
- exact bracket selection;
- fixture integrity;
- presence of all 20 ErgoAI predicates;
- generated ErgoAI regression queries.

## Python parity oracle

```bash
sara-ergo oracle --status married_joint --income 95129
```

Expected:

```text
filing_status=married_joint
taxable_income=95129
ergo_predicate=s1_a_iii
tax=22018
```

## Fixture validation

```bash
sara-ergo validate-fixtures
```

Output is written to:

```text
reports/section1_validation.json
```

## Render an ErgoAI query

```bash
sara-ergo render-query \
  --status married_joint \
  --income 95129 \
  --output reports/query_95129.ergo
```

## Direct ErgoAI execution

`src/sara_ergo/runner.py` takes a caller-supplied command template containing
`{file}`. It intentionally does not hard-code an ErgoAI launcher or installation
path.

This package therefore does **not** claim that ErgoAI itself was executed in the
build environment. The Python regression suite and static ErgoAI checks are run
and recorded here; actual engine parity should be run in the Stony Brook/SARA
development environment where ErgoAI is installed.

## Why this is useful beyond Week 1

The durable contribution is the validation pattern:

**SARA source rule → ErgoAI port → deterministic fixture → oracle → boundary
tests → JSON report**

That same structure can be reused as the migration expands into cross-references,
legal exceptions, variable bindings, dates, negation, and full benchmark cases.

See `WEEKLY_PROGRESS.md` for completed/deferred scope.
