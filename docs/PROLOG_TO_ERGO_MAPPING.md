# Prolog → ErgoAI mapping notes

## §1 arithmetic foundation

| SWI-Prolog pattern | ErgoAI form | Note |
|---|---|---|
| `Predicate(Var)` | `Predicate(?Var)` | ErgoAI variables use a `?` prefix. |
| `Head :- Body.` | `Head :- Body.` | Directional implication is retained. |
| `A, B` | `A, B` | Conjunction is retained. |
| `Tax is Expr` | `?Tax \is Expr` | ErgoAI arithmetic evaluation. |
| `_` | `?` | ErgoAI anonymous-variable form. |

The §1 helpers avoid events, dates, cross-references, and default negation. They
established the rule → fixture → oracle → report workflow.

## §2(b)(2)(B)–(C) dependency slice

| SARA Prolog pattern | ErgoAI form | Decision |
|---|---|---|
| ISO date string `"2014-07-09"` | Integer `20140709` | Lossless normalization makes numeric ordering chronological. |
| `is_before(A, B)` | `?A =< ?B` | SARA's helper is inclusive despite its name. |
| `\+ start_(Event, _)` | `\naf exists(?Start)^(start_(?Event, ?Start))` | Explicit not-exists avoids ErgoAI's Exists-Not interpretation of free variables. |
| `\+ s2_b_2_B(T, S, Y)` | `\naf s2_b_2_B(?T, ?S, ?Y)` | All three variables are bound earlier in the rule body. |
| Negative case test `\+ GoalWithVariables` | `\naf exists(Vars)^(GoalWithVariables)` | Contradiction means the positive existential query cannot be derived; it is not explicit negation. |

ErgoAI's `\neg` is not used: SARA's negative cases contain no explicit negative
fact. They ask whether the positive query fails under the benchmark's closed
case facts. Direct engine validation remains pending.
