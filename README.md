# SARA → ErgoAI Migration

## Goal

This repository incrementally translates small, verifiable slices of the public
[SARA statutory-reasoning benchmark](https://nlp.jhu.edu/law/sara/) to ErgoAI.
Each slice pairs rules with focused fixtures, deterministic reference checks,
runnable ErgoAI query files, tests, and machine-readable reports.

It is an incremental research project, not a complete SARA port or a production
tax system.

## Current status

### Week 1 — Arithmetic migration foundation

- Ported all 20 IRC §1 tax-bracket helper predicates.
- Added a decimal-based Python parity oracle and 53 regression fixtures.
- Covered the public `s1_a_2_iii_pos` example and every bracket boundary.
- Added static ErgoAI checks, query rendering, and a JSON validation report.

### Week 2 — §2 marital-status dependency and exception

- Ported the focused §2(b)(2)(B)–(C) dependency slice.
- Added the four authoritative SARA train cases
  `s2_b_2_B_{pos,neg}` and `s2_b_2_C_{pos,neg}`.
- Modeled the cross-reference from (C) to the nonresident-alien exception in (B).
- Added schema/provenance checks, case rendering, a deterministic Python
  reference evaluator, discrepancy classification, and case-level reports.
- Hardened the external engine runner for missing executables, invalid templates,
  timeouts, non-zero exits, stdout, and stderr.

The dependency exercised in Week 2 is:

```text
marriage / death / NRA interval facts
                 ↓
      §2(b)(2)(B) NRA exception
                 ↓ default negation
      §2(b)(2)(C) marital status at death
                 ↓
       entailment or contradiction query
```

## Architecture

- `ergo/` — hand-translated ErgoAI rules.
- `fixtures/` — small regression sets with upstream provenance.
- `src/sara_ergo/section1.py` — Week 1 arithmetic oracle.
- `src/sara_ergo/cases.py` — Week 2 fixture schema and loading.
- `src/sara_ergo/case_reference.py` — deterministic evaluator for the selected slice.
- `src/sara_ergo/case_render.py` — complete ErgoAI case-program rendering.
- `src/sara_ergo/case_validation.py` — comparison and discrepancy reports.
- `src/sara_ergo/runner.py` — caller-configured external engine execution.
- `tests/` — unit, CLI, rendering, static-rule, and regression tests.
- `reports/` — reproducible validation evidence and sample queries.

## Installation

Python 3.10 or newer is required.

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# POSIX: source .venv/bin/activate
python -m pip install -e ".[dev]"
```

## Tests

```bash
python -m pytest -q
```

GitHub Actions runs the suite on Python 3.10, 3.11, and 3.12. Normal CI does
not require SWI-Prolog or ErgoAI.

## Validation and CLI usage

All Week 1 commands remain supported.

```bash
sara-ergo oracle --status married_joint --income 95129
sara-ergo validate-fixtures
sara-ergo render-query --status married_joint --income 95129 \
  --output reports/query_95129.ergo
```

Week 2 commands:

```bash
sara-ergo validate-cases
sara-ergo render-case-query --case-id s2_b_2_C_neg \
  --output reports/week2_sample_query.ergo
sara-ergo validate-all
```

Successful aggregate validation reports 53 Week 1 cases and 4 Week 2 cases.
CLI data, file, case-ID, and rule-file errors return non-zero exit codes with a
concise error message.

## Upstream provenance

Week 2 uses only material from the official SARA archive:

- `statutes/source/section2`
- `statutes/prolog/section2.pl`
- `statutes/prolog/utils.pl`
- `cases/s2_b_2_B_pos.pl`
- `cases/s2_b_2_B_neg.pl`
- `cases/s2_b_2_C_pos.pl`
- `cases/s2_b_2_C_neg.pl`
- `splits/train`

Fixtures preserve the case filename, split, archive URL, and statute-file list.
ISO dates from SARA are normalized losslessly to `YYYYMMDD` integers in generated
ErgoAI programs so ordinary numeric comparison preserves chronological order.

## ErgoAI execution status

No ErgoAI launcher was found in the development environment. The project
therefore validates fixture structure, rule/query generation, static predicate
presence, and behavior of the independent Python reference evaluator. It does
not claim direct ErgoAI execution or engine parity.

`run_engine()` accepts a caller-supplied command template containing `{file}` for
an environment where ErgoAI is installed. Its subprocess paths are unit-tested
with mocks.

## SWI-Prolog status

SWI-Prolog was not installed in the development environment, so the original
cases were not executed locally. Expected labels come directly from the four
authoritative SARA case definitions. No Prolog output is fabricated.

## Limitations

- Only §1 arithmetic helpers and §2(b)(2)(B)–(C) are translated.
- The Week 2 Python evaluator is a focused reference implementation, not an
  ErgoAI emulator and not a general legal rule engine.
- Direct Prolog-to-ErgoAI semantic parity remains unverified by either engine.
- Open intervals use default negation over missing endpoints; the translation is
  explicit about ErgoAI's not-exists quantifier but still needs engine testing.
- The full §2 head-of-household rule, §7703, §151, §152, other statutes, and the
  complete benchmark remain out of scope.

## Next step

Run the generated Week 2 programs in a real ErgoAI installation, compare engine
results with the committed report, and then extend one level upward into the
§2(b)(1) head-of-household dependency chain without broadening fixture scope.

See [WEEKLY_PROGRESS.md](WEEKLY_PROGRESS.md) and
[docs/WEEK2_DEPENDENCY_SLICE.md](docs/WEEK2_DEPENDENCY_SLICE.md) for the research
record and translation details.
