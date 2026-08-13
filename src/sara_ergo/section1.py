from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_UP
from enum import Enum
from typing import Iterable


class FilingStatus(str, Enum):
    MARRIED_JOINT = "married_joint"
    HEAD_OF_HOUSEHOLD = "head_of_household"
    SINGLE = "single"
    MARRIED_SEPARATE = "married_separate"


@dataclass(frozen=True)
class TaxBracket:
    lower_exclusive: int | None
    upper_inclusive: int | None
    base_tax: Decimal
    base_income: int
    rate: Decimal
    ergo_predicate: str

    def contains(self, taxable_income: int) -> bool:
        above_lower = True if self.lower_exclusive is None else taxable_income > self.lower_exclusive
        below_upper = True if self.upper_inclusive is None else taxable_income <= self.upper_inclusive
        return above_lower and below_upper

    def tax(self, taxable_income: int) -> int:
        raw = self.base_tax + Decimal(taxable_income - self.base_income) * self.rate
        return int(raw.quantize(Decimal("1"), rounding=ROUND_HALF_UP))


D = Decimal

BRACKETS: dict[FilingStatus, tuple[TaxBracket, ...]] = {
    FilingStatus.MARRIED_JOINT: (
        TaxBracket(None, 36900, D("0"), 0, D("0.15"), "s1_a_i"),
        TaxBracket(36900, 89150, D("5535"), 36900, D("0.28"), "s1_a_ii"),
        TaxBracket(89150, 140000, D("20165"), 89150, D("0.31"), "s1_a_iii"),
        TaxBracket(140000, 250000, D("35928.50"), 140000, D("0.36"), "s1_a_iv"),
        TaxBracket(250000, None, D("75528.50"), 250000, D("0.396"), "s1_a_v"),
    ),
    FilingStatus.HEAD_OF_HOUSEHOLD: (
        TaxBracket(None, 29600, D("0"), 0, D("0.15"), "s1_b_i"),
        TaxBracket(29600, 76400, D("4440"), 29600, D("0.28"), "s1_b_ii"),
        TaxBracket(76400, 127500, D("17544"), 76400, D("0.31"), "s1_b_iii"),
        TaxBracket(127500, 250000, D("33385"), 127500, D("0.36"), "s1_b_iv"),
        TaxBracket(250000, None, D("77485"), 250000, D("0.396"), "s1_b_v"),
    ),
    FilingStatus.SINGLE: (
        TaxBracket(None, 22100, D("0"), 0, D("0.15"), "s1_c_i"),
        TaxBracket(22100, 53500, D("3315"), 22100, D("0.28"), "s1_c_ii"),
        TaxBracket(53500, 115000, D("12107"), 53500, D("0.31"), "s1_c_iii"),
        TaxBracket(115000, 250000, D("31172"), 115000, D("0.36"), "s1_c_iv"),
        TaxBracket(250000, None, D("79772"), 250000, D("0.396"), "s1_c_v"),
    ),
    FilingStatus.MARRIED_SEPARATE: (
        TaxBracket(None, 18450, D("0"), 0, D("0.15"), "s1_d_i"),
        TaxBracket(18450, 44575, D("2767.50"), 18450, D("0.28"), "s1_d_ii"),
        TaxBracket(44575, 70000, D("10082.50"), 44575, D("0.31"), "s1_d_iii"),
        TaxBracket(70000, 125000, D("17964.25"), 70000, D("0.36"), "s1_d_iv"),
        TaxBracket(125000, None, D("37764.25"), 125000, D("0.396"), "s1_d_v"),
    ),
}


def bracket_for(status: FilingStatus, taxable_income: int) -> TaxBracket:
    if taxable_income < 0:
        raise ValueError("taxable_income must be non-negative")
    for bracket in BRACKETS[status]:
        if bracket.contains(taxable_income):
            return bracket
    raise AssertionError("No tax bracket matched; bracket table is inconsistent")


def calculate_tax(status: FilingStatus, taxable_income: int) -> int:
    return bracket_for(status, taxable_income).tax(taxable_income)


def boundary_incomes(status: FilingStatus) -> Iterable[int]:
    seen: set[int] = set()
    for bracket in BRACKETS[status]:
        if bracket.upper_inclusive is None:
            continue
        for value in (
            bracket.upper_inclusive - 1,
            bracket.upper_inclusive,
            bracket.upper_inclusive + 1,
        ):
            if value >= 0 and value not in seen:
                seen.add(value)
                yield value
