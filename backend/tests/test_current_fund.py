"""Current-fund question and its use in the analysis (category 17)."""
import pytest

from app.agents.interviewer import CONFIRM, InterviewState, ScriptedInterviewer
from app.calc.fees import FeeTerms
from app.calc.scenarios import compare
from app.intake import BY_KEY, ParseError, parse_answer, parse_fund

from .helpers import DEFAULT_FUNDS, analyze, fund, profile, snapshot

FUND = pytest.mark.cat("17 קרן נוכחית")
NAMES = ["אינפיניטי פנסיה מקיפה", "הראל פנסיה", "כלל פנסיה", "מגדל מקפת אישית", "מיטב פנסיה מקיפה"]
BASE = dict(age=38, retirement_age=67, salary=18_000, balance=420_000,
            contribution_rate=0.185, salary_growth=0.0, scenario_returns={"central": 0.035})


# --- parsing: exact name or one unambiguous match, never a guess -------------------

@FUND
@pytest.mark.parametrize("text,expected", [
    ("הראל פנסיה", "הראל פנסיה"), ("הראל", "הראל פנסיה"), ("אני בהראל", "הראל פנסיה"),
    ("  מיטב  ", "מיטב פנסיה מקיפה"), ("אינפיניטי", "אינפיניטי פנסיה מקיפה"),
])
def test_parse_fund_accepts_one_match(text, expected):
    """שם קרן מלא או חלקי שמתאים לקרן אחת ← הקרן הנכונה"""
    assert parse_fund(text, NAMES) == expected


@FUND
@pytest.mark.parametrize("text", ["פנסיה", "קרן", "פניקס", "א", "", "הראל וכלל"])
def test_parse_fund_rejects_unclear(text):
    """שם שלא מתאים לקרן אחת ברשימה (או מתאים לכמה) ← נדחה, לא מנחשים"""
    with pytest.raises(ParseError):
        parse_fund(text, NAMES)


@FUND
def test_parse_fund_without_list_rejects():
    """אין רשימת קרנות ← כל תשובה נדחית"""
    with pytest.raises(ParseError):
        parse_answer(BY_KEY["current_fund"], "הראל", {}, [])


# --- interview ---------------------------------------------------------------------

def chat(bot, answers):
    t = bot.step(InterviewState(), None)
    for a in answers:
        t = bot.step(t.state, a)
    return t


@FUND
def test_fund_question_asked_with_fund_names():
    """יש קרנות בנתוני השוק ← השאלה נשאלת אחרי הצבירה, עם הקרנות כתשובות מהירות"""
    bot = ScriptedInterviewer(NAMES)
    t = chat(bot, ["עידו", "38", "18000", "420 אלף"])
    assert t.field == "current_fund"
    assert set(NAMES) <= set(t.quick_replies) and "לא יודע/ת" in t.quick_replies


@FUND
def test_fund_question_skipped_without_market_funds():
    """אין קרנות בנתוני השוק ← השאלה לא נשאלת"""
    t = chat(ScriptedInterviewer([]), ["עידו", "38", "18000", "420 אלף"])
    assert t.field == "deposit_fee_pct"


@FUND
def test_chat_stores_fund_in_profile_and_unknown_is_rejected():
    """קרן מהרשימה ← נשמרת בפרופיל. קרן אחרת ← נדחית והשאלה חוזרת"""
    bot = ScriptedInterviewer(NAMES)
    t = chat(bot, ["עידו", "38", "18000", "420 אלף", "קרן שלא קיימת"])
    assert t.field == "current_fund" and "לא מצאתי" in t.messages[0]
    t = bot.step(t.state, "כלל")
    assert t.state.answers["current_fund"] == "כלל פנסיה"
    for a in ["2%", "0.3", "נשוי", "36", "2", "67", "דלג", CONFIRM]:
        t = bot.step(t.state, a)
    assert t.profile["current_fund"] == "כלל פנסיה"


@FUND
def test_chat_skipping_fund_keeps_it_empty():
    """'לא יודע' בשאלת הקרן ← ממשיכים בלי קרן, בלי נתון חסר"""
    bot = ScriptedInterviewer(NAMES)
    t = chat(bot, ["עידו", "38", "18000", "420 אלף", "לא יודע/ת"])
    assert t.state.answers["current_fund"] is None and t.field == "deposit_fee_pct"
    assert "current_fund" not in t.state.missing


# --- analysis ----------------------------------------------------------------------

def titles(r):
    return " | ".join(f["title"] for f in r["findings"])


@FUND
def test_own_fund_is_not_offered_as_an_alternative():
    """הקרן של המשתמש ← לא מופיעה בחלופות ולא בממצאי המעבר"""
    r = analyze(profile(current_fund="קרן ג"))
    assert "מעבר לקרן ג" not in titles(r)
    assert r["market"]["context"]["funds_compared"] == len(DEFAULT_FUNDS) - 1
    assert r["scenarios"]["compared_fund"] != "קרן ג"


@FUND
def test_own_fund_stays_in_market_statistics():
    """הקרן של המשתמש ← נשארת בטווח ובחציון של השוק"""
    own = analyze(profile(current_fund="קרן ה"))["market"]["context"]
    none = analyze()["market"]["context"]
    assert own["deposit_fee_range"] == none["deposit_fee_range"] == [1.0, 1.73]
    assert own["deposit_fee_median"] == none["deposit_fee_median"]


@FUND
def test_own_fund_calcs_use_the_market_average_of_that_fund():
    """קרן ג' (1.47% / 0.16%) ← own_dep ו-own_acc מהנתון, וחיסכון שנה ראשונה כמו בחישוב ישיר"""
    r = analyze(profile(current_fund="קרן ג"))
    c = r["calcs"]
    assert c["own_dep"]["value"] == 1.47 and c["own_acc"]["value"] == 0.16
    direct = compare(current=FeeTerms(2.0, 0.30), alternative=FeeTerms(1.47, 0.16), **BASE)
    assert c["own_y1"]["value"] == round(direct.first_year_fee_saving)
    assert r["market"]["context"]["current_fund"] == "קרן ג"
    assert r["market"]["context"]["current_fund_deposit_fee"] == 1.47


@FUND
def test_finding_when_paying_more_than_own_fund_average():
    """שילם יותר מהממוצע של קרנו ← ממצא בסיכון נמוך עם שם הקרן ופנייה אליה"""
    r = analyze(profile(current_fund="קרן ג"))
    f = next(x for x in r["findings"] if x["finding_id"] == "F-own-fund")
    assert f["risk"] == "low" and f["certainty"] == 2 and "קרן ג" in f["title"]
    assert "לפנות לקרן ג" in f["next_step"]
    negotiate = next(x for x in r["findings"] if x["finding_id"] == "F-negotiate")
    assert "לפנות לקרן ג" in negotiate["next_step"]


@FUND
def test_no_own_fund_finding_when_at_or_below_own_average():
    """משלם פחות מהממוצע של קרנו ← אין ממצא כזה"""
    r = analyze(profile(current_fund="קרן ה", deposit_fee_pct=1.0, accumulation_fee_pct=0.10))
    assert all(f["finding_id"] != "F-own-fund" for f in r["findings"])


@FUND
def test_unknown_or_missing_fund_behaves_like_before():
    """קרן שלא בנתוני השוק או בלי קרן ← התוצאה זהה לניתוח בלי קרן, עם הערה אם נבחרה קרן"""
    base = analyze()
    for fund_name in (None, "קרן שלא קיימת"):
        r = analyze(profile(current_fund=fund_name))
        assert [f["finding_id"] for f in r["findings"]] == [f["finding_id"] for f in base["findings"]]
        assert r["market"]["context"]["funds_compared"] == len(DEFAULT_FUNDS)
    note = analyze(profile(current_fund="קרן שלא קיימת"))["market"]["context"].get("current_fund_note")
    assert note and "לא נמצאת" in note


@FUND
def test_only_fund_in_market_is_not_excluded():
    """הקרן היחידה בנתוני השוק היא של המשתמש ← ממשיכים להשוות אליה, בלי קריסה"""
    r = analyze(profile(current_fund="קרן ג"), snap=snapshot([fund("קרן ג", 1.47, 0.16)]))
    assert r["status"] == "ok"


@FUND
def test_own_fund_with_no_material_gap_to_others_still_reports_own_gap():
    """הקרן שלך הזולה ביותר ואתה משלם יותר ממנה ← ממצא הקרן הנוכחית מוצג, לא 'אין פער'"""
    snap = snapshot([fund("קרן ז", 0.5, 0.05), fund("קרן ח", 2.0, 0.30), fund("קרן ט", 2.0, 0.30)])
    r = analyze(profile(current_fund="קרן ז"), snap=snap)
    ids = [f["finding_id"] for f in r["findings"]]
    assert "F-own-fund" in ids and "F-no-gap" not in ids
