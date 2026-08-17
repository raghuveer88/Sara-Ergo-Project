# SARA → ErgoAI Weekly Progress

## Week 1 — Arithmetic migration foundation

### Goal

Establish a small, complete migration and validation workflow before translating
statutes with cross-references, temporal conditions, and negation.

### Work completed

- Selected the self-contained IRC §1 tax-bracket helpers.
- Ported all 20 §1 arithmetic predicates to ErgoAI syntax.
- Added a decimal-based Python parity oracle.
- Added the public `s1_a_2_iii_pos` regression (`95129 → 22018`).
- Added values immediately below, at, and above every bracket boundary.
- Added predicate-presence checks, query rendering, and JSON reports.
- Documented the initial Prolog-to-ErgoAI syntax mapping.

### Validation

- 53 fixture expectations matched the Python oracle.
- Boundary tests selected the expected bracket predicates.
- Static checks found all 20 ErgoAI predicates exactly once.

### Limitations

- No higher-level statute or case facts were translated.
- Cross-section dependencies, temporal reasoning, and negation were deferred.
- Neither SWI-Prolog nor ErgoAI engine execution was claimed.

## Week 2 — §2 marital-status dependency and exception

### Goal

Move from isolated arithmetic into a small end-to-end statutory reasoning slice
with real case facts, a cross-reference, positive and contradiction labels,
temporal conditions, and an authentic exception.

### Upstream source

The official JHU SARA archive supplied:

- `statutes/source/section2`
- `statutes/prolog/section2.pl`
- `statutes/prolog/utils.pl`
- train cases `s2_b_2_B_pos`, `s2_b_2_B_neg`, `s2_b_2_C_pos`, and
  `s2_b_2_C_neg`

### Dependency chain

```text
case event facts
  → §2(b)(2)(B): spouse was a nonresident alien during the tax year
  → §2(b)(2)(C): spouse died during the tax year, unless (B) applies
  → expectation-aware case query
  → entailment / contradiction comparison
```

The `s2_b_2_C_neg` case is the key exception case: the death facts would satisfy
the general part of (C), but the spouse's open-ended nonresident-alien status
makes (B) true and blocks (C).

### Work completed

- Added `ergo/section2_marital_status.ergo` with date helpers, interval overlap,
  §2(b)(2)(B), §2(b)(2)(C), and explicit not-exists handling.
- Added four focused, provenance-rich fixtures using SARA's authoritative labels.
- Added strict schema validation, duplicate detection, and case lookup.
- Added a deterministic Python evaluator for the selected dependency slice.
- Added positive and contradiction query rendering with correct existential
  scoping under ErgoAI default negation.
- Added static rule-file/predicate checks and discrepancy categories.
- Added `validate-cases`, `render-case-query`, and `validate-all` CLI commands.
- Preserved all Week 1 commands.
- Hardened the external engine runner and added mocked subprocess tests.
- Generalized project metadata and added Python 3.10–3.12 CI.

### Validation

- Week 1: 53/53 arithmetic fixtures matched.
- Week 2: 4/4 authoritative outcomes matched the focused Python evaluator.
- Aggregate: 57/57 validation cases matched.
- Test suite: 48 tests passed.
- Generated programs were statically checked and written for later ErgoAI use.

### Results

The project now demonstrates a complete case path from SARA facts through a
dependent statute and exception to a labeled query and JSON discrepancy report.
The report explicitly records `engine_status: not_executed`.

### Limitations

- `swipl` was unavailable, so SWI-Prolog execution was not performed. Expected
  results were obtained from the authoritative SARA cases.
- No ErgoAI launcher was available, so direct ErgoAI execution was not performed.
- Date normalization and negation syntax were documented and statically tested,
  but remain to be exercised in the ErgoAI engine.
- The work does not implement all of §2 or claim full SARA parity.

## Next planned work

Execute the generated case programs under ErgoAI, record real engine results,
then extend the verified chain into one small §2(b)(1) head-of-household case.
