# Week 1 Progress — SARA → ErgoAI

## Goal

Establish a small but complete migration/validation workflow instead of doing a
large unverified translation.

## Completed

- Reviewed the public SARA project structure and SWI-Prolog execution model.
- Selected §1 tax-bracket helpers as the first migration slice.
- Ported all 20 §1 arithmetic helper predicates to ErgoAI syntax.
- Added a decimal-based Python parity oracle.
- Added the public SARA `s1_a_2_iii_pos` regression (`95129 -> 22018`).
- Added values immediately below, at, and above every tax-bracket boundary.
- Added static checks that every expected ErgoAI predicate exists exactly once.
- Added an ErgoAI query-file renderer.
- Added machine-readable JSON validation reports.
- Documented the Prolog-to-ErgoAI syntax decisions used in this slice.

## Deliberately deferred

This is not presented as a full SARA port. The following remain:

- higher-level §1 predicates;
- `s2`, `s63`, `s7703`, and other cross-section dependencies;
- case facts and event predicates;
- temporal/date semantics;
- negation-as-failure parity;
- the complete 276 entailment and 100 numerical benchmark cases;
- direct ErgoAI-engine execution in CI.

## Suggested next slice

Port one short dependency chain end-to-end with case facts, a cross-reference,
one exception/negation condition, SWI-Prolog vs ErgoAI comparison, and discrepancy
classification.
