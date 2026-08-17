# Technical note — §2 marital-status dependency

## Selected statute and predicates

This slice translates IRC §2(b)(2)(B) and §2(b)(2)(C) as represented by SARA:

- `s2_b_2_B/3`: a taxpayer is considered not married if the spouse is a
  nonresident alien at any time during the taxable year;
- `s2_b_2_C/4`: a taxpayer is considered married if the spouse died during the
  taxable year, except when that spouse is described in (B).

The supporting predicates normalize year boundaries, compare dates, and treat
missing interval endpoints as open.

```mermaid
flowchart TD
    F[Marriage, agent, death, NRA interval facts]
    B[§2\(b\)\(2\)\(B\) s2_b_2_B]
    C[§2\(b\)\(2\)\(C\) s2_b_2_C]
    Q[Case query]
    R[Entailment or contradiction]
    F --> B
    F --> C
    B -->|default-negated exception| C
    C --> Q --> R
```

## Why this slice

The initial migration stage covered §1 arithmetic. Section 1 relies on legal filing status, so §2's
status rules are a natural next layer. These two adjacent subsections form a
small dependency with a genuine exception, temporal overlap, multiple event-role
facts, and matched positive/negative SARA cases. The slice is narrow enough to
validate without pretending that all head-of-household law has been ported.

## Upstream files and fixture selection

The source of truth is `https://nlp.jhu.edu/law/sara/sara.tar.gz`:

- `statutes/source/section2`
- `statutes/prolog/section2.pl`
- `statutes/prolog/utils.pl`
- `cases/s2_b_2_B_pos.pl` and `cases/s2_b_2_B_neg.pl`
- `cases/s2_b_2_C_pos.pl` and `cases/s2_b_2_C_neg.pl`
- `splits/train`, which lists all four cases

Only those four cases are retained. Their event facts are transcribed into
structured JSON. Dates are normalized from ISO strings to `YYYYMMDD` integers;
the people, events, years, queries, labels, and omitted interval endpoints remain
faithful to the source cases.

## Prolog → ErgoAI translation

SARA's `is_before/2` actually implements inclusive `=<`, which the port retains.
Year boundaries are computed as `YYYY0101` and `YYYY1231`.

The non-obvious issue is missing interval endpoints. Prolog's
`\+ start_(Event, _)` means that no start fact exists. ErgoAI documents a
different default interpretation for a non-ground variable under plain `\naf`.
The translation follows section 19.2 of the
[ErgoAI Reasoner User's Manual](https://coherentknowledge.com/wp-content/uploads/2020/12/ergoai-2.1-reasoner-manual.pdf).
The port therefore writes:

```text
\naf exists(?Start)^(start_(?Event, ?Start))
```

The same rule is used for missing end facts. In `s2_b_2_C`, taxpayer, spouse,
and year have already been bound by positive goals before
`\naf s2_b_2_B(...)` is evaluated.

## Negative-query behavior

SARA contradiction cases use Prolog negation-as-failure around a positive query.
They do not assert an explicitly negative statute fact. The renderer therefore
turns a variable-bearing contradiction query into:

```text
?- \naf exists(?Marriage, ?Spouse)^(
       s2_b_2_C(bob, ?Marriage, ?Spouse, 2014)
   ), ...
```

This asks whether no witness satisfies the positive target. It deliberately does
not use ErgoAI explicit negation (`\neg`).

## Validation approach and results

The JSON loader checks required fields, types, IDs, outcomes, predicate names,
and provenance. Static validation checks referenced rule files and target
predicate definitions. A focused Python evaluator independently applies interval
overlap and the (B) → (C) exception dependency.

All four authoritative labels match the evaluator:

- (B) applies during the open-start NRA interval in 2013;
- (B) does not apply after that interval ends, in 2015;
- (C) applies to the 2014 death case without NRA facts;
- (C) is blocked in the otherwise matching case with open-ended NRA status.

The JSON report classifies all four as `match`, records
`execution_mode: python_reference`, and records `engine_status: not_executed`.

## Unresolved questions and next step

Neither SWI-Prolog nor ErgoAI was installed in the implementation environment.
The original case labels were read from SARA, but no local Prolog output or
ErgoAI result is claimed. The explicit quantifier syntax and normalized-date
rules must next be executed under ErgoAI. After that check, the smallest useful
extension is one §2(b)(1) head-of-household case that consumes this status logic.
