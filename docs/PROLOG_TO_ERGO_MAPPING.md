# Prolog → ErgoAI mapping notes used in Week 1

This week intentionally limits the executable port to the self-contained arithmetic
predicates in SARA §1.

| SWI-Prolog pattern | Week-1 ErgoAI form | Note |
|---|---|---|
| `Predicate(Var)` | `Predicate(?Var)` | Ergo variables are prefixed with `?`. |
| `Head :- Body.` | `Head :- Body.` | Directional implication is retained. |
| `A, B` | `A, B` | Conjunction is retained. |
| `A ; B` | `A ; B` | Disjunction is available but not needed here. |
| `\+ Goal` | `\naf Goal` | Deferred to a later semantic-parity slice. |
| `Tax is Expr` | `?Tax \is Expr` | Ergo arithmetic evaluator. |
| `_` | `?` or `?_` | Ergo anonymous-variable form. |

## Why arithmetic first?

The §1 bracket helpers avoid most semantic ambiguity. They establish the migration
workflow before we touch:

- event-role predicates such as `agent_`, `patient_`, `start_`, `end_`;
- date and interval reasoning;
- section cross-references;
- default negation and legal exceptions;
- full case execution.

The reusable pattern is:

**source rule → ErgoAI rule → fixture → parity oracle → regression report**
