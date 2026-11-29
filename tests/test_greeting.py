"""The user is addressed by the name given in the chat, and never by a placeholder."""
import pytest

from app import intake
from app.agents.interviewer import InterviewState, ScriptedInterviewer

CHAT = pytest.mark.cat("16 פנייה בשם")


def start():
    bot = ScriptedInterviewer()
    return bot, bot.step(InterviewState(), None)


@CHAT
def test_greets_by_name_right_after_it_is_given():
    bot, t = start()
    t = bot.step(t.state, "יוסי")
    assert t.messages[0] == "שלום יוסי, נעים להכיר!"


@CHAT
@pytest.mark.parametrize("text", ["קוראים לי יוסי", "שמי יוסי.", "אני יוסי", "השם שלי הוא יוסי"])
def test_only_the_name_is_kept(text):
    assert intake.parse_answer(intake.BY_KEY["name"], text, {}) == "יוסי"


@CHAT
def test_a_name_that_starts_like_a_prefix_is_not_cut():
    assert intake.parse_answer(intake.BY_KEY["name"], "אניה", {}) == "אניה"


@CHAT
def test_skipping_the_name_uses_no_name():
    bot, t = start()
    t = bot.step(t.state, "דלג")
    assert not any("שלום" in m or "None" in m or "משתמש/ת" in m for m in t.messages)
