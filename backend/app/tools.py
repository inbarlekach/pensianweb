"""Small tools around the report: "what if" and a ready message to the fund.
Same rule as everywhere: every number comes from code, and text only quotes those numbers."""
from __future__ import annotations

import math
from typing import Any

from pydantic import ValidationError

from . import rules
from .calc.fees import FeeTerms
from .calc.scenarios import compare
from .models import Profile

SCENARIOS = ("conservative", "central", "optimistic")
FEE_FIELDS = {"deposit_fee_pct": ("deposit", "דמי ניהול מהפקדות"),
              "accumulation_fee_pct": ("accumulation", "דמי ניהול מצבירה")}


class ToolError(ValueError):
    def __init__(self, message: str, field: str | None = None):
        super().__init__(message)
        self.message, self.field = message, field


def _fee(raw: Any, field: str, cap: float) -> float:
    label = FEE_FIELDS[field][1]
    if isinstance(raw, bool) or not isinstance(raw, (int, float)) or not math.isfinite(raw):
        raise ToolError(f"{label}: יש להזין מספר.", field)
    if not 0 <= raw <= cap:
        raise ToolError(f"{label}: יש להזין מספר בין 0 ל-{cap:g}.", field)
    return float(raw)


def what_if(profile_raw: Any, deposit_fee_pct: Any, accumulation_fee_pct: Any, assumptions: dict) -> dict:
    """The user's own profile with other fees. Needs no market data. A negative gap means worse terms."""
    caps = {k: assumptions["legal_fee_caps_pct"][k] for k in ("deposit", "accumulation")}
    try:
        p = Profile.model_validate(profile_raw)
    except ValidationError:
        raise ToolError("נתוני הפרופיל חסרים או לא תקינים.")
    problems = rules.check_profile(p, caps)
    if problems:
        raise ToolError("נתוני הפרופיל אינם עקביים: " + "; ".join(problems))
    terms = FeeTerms(_fee(deposit_fee_pct, "deposit_fee_pct", caps["deposit"]),
                     _fee(accumulation_fee_pct, "accumulation_fee_pct", caps["accumulation"]))
    c = compare(age=p.age, retirement_age=p.planned_retirement_age, salary=p.gross_monthly_salary,
                balance=p.accumulated_balance, contribution_rate=assumptions["contribution_rate"]["value"],
                salary_growth=assumptions["salary_growth_real_annual"]["value"],
                scenario_returns={k: assumptions["scenarios"][k]["annual_real_return"] for k in SCENARIOS},
                current=FeeTerms(p.deposit_fee_pct, p.accumulation_fee_pct), alternative=terms)
    central = next(s for s in c.scenarios if s.scenario == "central")
    return {
        "status": "ok",
        "retirement_age": p.planned_retirement_age,
        "terms": {"deposit_fee_pct": terms.deposit_fee_pct, "accumulation_fee_pct": terms.accumulation_fee_pct},
        "first_year_saving": round(c.first_year_fee_saving),
        "scenarios": [{"scenario": s.scenario, "label": assumptions["scenarios"][s.scenario]["label"],
                       "annual_real_return": s.annual_return, "current_final": round(s.current_final),
                       "what_if_final": round(s.alternative_final), "gap": round(s.gap_at_retirement)}
                      for s in c.scenarios],
        # Year-end balances of the central scenario, for the fee slider: the first is at age start_age + 1.
        "yearly": {"start_age": p.age,
                   **{key: [round(x) for x in getattr(central, attr)]
                      for key, attr in (("current", "current_yearly"), ("what_if", "alternative_yearly"))}},
    }


SLIDER_STEPS = 20


def fee_slider(profile_raw: Any, target_deposit_fee_pct: Any, target_accumulation_fee_pct: Any, assumptions: dict) -> dict:
    """Everything the fee slider shows, calculated here: SLIDER_STEPS + 1 positions from the user's own fees
    (position 0) to the target fees (the last one), each with its own yearly balances. The page only
    picks a position and animates between them; it never calculates an amount."""
    caps = {k: assumptions["legal_fee_caps_pct"][k] for k in ("deposit", "accumulation")}
    try:
        p = Profile.model_validate(profile_raw)
    except ValidationError:
        raise ToolError("נתוני הפרופיל חסרים או לא תקינים.")
    dep_to = _fee(target_deposit_fee_pct, "deposit_fee_pct", caps["deposit"])
    acc_to = _fee(target_accumulation_fee_pct, "accumulation_fee_pct", caps["accumulation"])
    points, base = [], None
    for i in range(SLIDER_STEPS + 1):
        t = i / SLIDER_STEPS
        dep = round(p.deposit_fee_pct + (dep_to - p.deposit_fee_pct) * t, 4)
        acc = round(p.accumulation_fee_pct + (acc_to - p.accumulation_fee_pct) * t, 4)
        r = what_if(profile_raw, dep, acc, assumptions)
        mid = next(s for s in r["scenarios"] if s["scenario"] == "central")
        base = base or {"current_final": mid["current_final"], "current_yearly": r["yearly"]["current"]}
        points.append({"deposit_fee_pct": dep, "accumulation_fee_pct": acc, "final": mid["what_if_final"],
                       "gap": mid["gap"], "first_year_saving": r["first_year_saving"], "yearly": r["yearly"]["what_if"],
                       "gap_yearly": [w - c for w, c in zip(r["yearly"]["what_if"], r["yearly"]["current"])]})
    every = [g for pt in points for g in pt["gap_yearly"]]
    return {"status": "ok", "start_age": p.age, "retirement_age": p.planned_retirement_age, **base, "points": points,
            "gap_range": [min(0, min(every)), max(0, max(every))]}


def fund_message(calcs: dict, median_fund: str, report_period: int) -> dict:
    """A request to the current fund, quoting only the user's fees and the published average.
    No savings estimate: it rests on our assumptions, and the fund has no reason to accept them."""
    pct = lambda k: f"{calcs[k].value:.2f}%"
    year, month = divmod(report_period, 100)
    return {
        "subject": "בקשה להפחתת דמי ניהול בקרן הפנסיה",
        "body": "\n".join([
            "שלום,",
            "",
            "אני עמית/ה בקרן הפנסיה שלכם, ומבקש/ת לבדוק הפחתה של דמי הניהול שלי.",
            "",
            "דמי הניהול שלי היום:",
            f"• מהצבירה: {pct('cur_acc')} לשנה",
            f"• מההפקדות: {pct('cur_dep')} מכל הפקדה",
            "",
            f"לפי נתוני פנסיה-נט של רשות שוק ההון (תקופת דיווח {month:02d}/{year}), "
            f"הממוצע שנגבה בפועל ב{median_fund} הוא {pct('median_acc')} מהצבירה ו-{pct('median_dep')} מההפקדות.",
            "",
            "אשמח לקבל בכתב:",
            "• הצעה לדמי ניהול נמוכים יותר, ברמה דומה",
            "• לכמה זמן ההצעה תקפה, ומה יקרה כשהיא תסתיים",
            "",
            "תודה,",
            "[שם מלא]",
            "[טלפון לחזרה]",
        ]),
    }


COIN_UNITS = (500, 1_000, 2_000, 5_000, 10_000, 20_000, 50_000, 100_000, 200_000, 500_000)
MAX_COINS, MIN_COINS = 20, 3


def money_race(current_yearly: list[float], alternative_yearly: list[float], start_age: int) -> dict | None:
    """The gap between two fee levels as coins that drop on the way to retirement.
    Each coin is `unit_ils` of the gap, and drops at the first age when the gap reaches it.
    None when the gap is too small (or negative) to show honestly."""
    gaps = [b - a for a, b in zip(current_yearly, alternative_yearly)]
    if not gaps or gaps[-1] < MIN_COINS * COIN_UNITS[0]:
        return None
    unit = next((u for u in COIN_UNITS if gaps[-1] / u < MAX_COINS + 1), COIN_UNITS[-1])
    drops = [start_age + 1 + next(i for i, g in enumerate(gaps) if g >= k * unit)
             for k in range(1, int(gaps[-1] // unit) + 1)]
    if len(drops) < MIN_COINS:
        return None
    end_age = start_age + len(gaps)
    return {"unit_ils": unit, "drop_ages": drops, "last_decade": sum(a > end_age - 10 for a in drops)}
