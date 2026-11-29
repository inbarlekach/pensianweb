"""Guards that keep the accessibility fixes in place (IS 5568 / WCAG 2.0 AA).

These are static checks. Passing them is NOT proof that the site conforms: that needs a
manual review with a keyboard and a screen reader, and a licensed accessibility consultant.
"""
import re
from pathlib import Path

import pytest

A11Y = pytest.mark.cat("14 נגישות")
STATIC = Path(__file__).resolve().parents[1] / "app" / "static"
HTML = (STATIC / "index.html").read_text(encoding="utf-8")
JS = (STATIC / "app.js").read_text(encoding="utf-8")
CSS = (STATIC / "styles.css").read_text(encoding="utf-8")


def tokens(selector: str) -> dict:
    out: dict = {}
    for body in re.findall(r"^" + re.escape(selector) + r"\s*\{(.*?)\}", CSS, flags=re.M | re.S):
        out.update(re.findall(r"(--[\w-]+):\s*(#[0-9a-fA-F]{6})", body))
    return out


LIGHT = tokens(":root")
DARK = {**LIGHT, **tokens(':root[data-theme="dark"]')}


def contrast(a: str, b: str) -> float:
    def lum(c):
        ch = [int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)]
        r, g, bl = [v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4 for v in ch]
        return 0.2126 * r + 0.7152 * g + 0.0722 * bl
    hi, lo = sorted((lum(a), lum(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


@A11Y
@pytest.mark.parametrize("theme", [LIGHT, DARK], ids=["light", "dark"])
@pytest.mark.parametrize("fg,bg", [
    ("--ink", "--canvas"), ("--ink", "--surface"), ("--muted", "--canvas"), ("--muted", "--surface"),
    ("--muted", "--tile"), ("--brand-text", "--surface"), ("--brand-text", "--tile-2"),
    ("--emerald", "--surface"), ("--sky-ink", "--sky-bg"), ("--amber-ink", "--amber-bg"),
    ("--danger-ink", "--danger-bg"),
])
def test_text_contrast(theme, fg, bg):
    assert contrast(theme[fg], theme[bg]) >= 4.5, f"{fg} על {bg}"


@A11Y
def test_language_direction_skip_link_and_live_region():
    assert '<html lang="he" dir="rtl">' in HTML
    assert 'class="skip-link" href="#main"' in HTML and 'id="main"' in HTML
    assert 'id="announcer" role="status"' in HTML


@A11Y
def test_zoom_is_not_blocked():
    assert "user-scalable=no" not in HTML and "maximum-scale" not in HTML


@A11Y
def test_every_visible_input_has_a_name():
    for tag in re.findall(r"<input\b[^>]*>", HTML):
        if 'type="file"' in tag and "hidden" in tag:
            continue
        i = re.search(r'id="([\w-]+)"', tag)
        wrapped = i and re.search(r"<label[^>]*>\s*<input[^>]*id=\"" + i.group(1) + '"', HTML)
        assert "aria-label" in tag or wrapped or (i and f'for="{i.group(1)}"' in HTML), tag


@A11Y
def test_sign_in_form_allows_password_managers():
    assert 'autocomplete="username"' in HTML and 'autocomplete="new-password"' in HTML
    assert "current-password" in JS
    assert "onpaste" not in HTML and '"paste"' not in JS
    assert 'id="auth-show"' in HTML and 'id="auth-error" role="alert"' in HTML


@A11Y
def test_statement_is_reachable_and_does_not_overclaim():
    assert 'id="btn-a11y-statement"' in HTML
    assert "הצהרת נגישות" in JS and "איננו מצהירים שהוא עומד בתקן במלואו" in JS


@A11Y
def test_chart_has_text_alternative_and_reduced_motion():
    assert "chartTable(" in JS and 'role="img"' in JS and "borderDash" in JS
    assert "prefers-reduced-motion" in CSS and "prefers-reduced-motion" in JS


@A11Y
def test_navigation_marks_current_page_and_moves_focus():
    assert 'aria-current="page"' in HTML and 'setAttribute("aria-current", "page")' in JS
    assert "focusEl(document.querySelector(`#screen-${name} h1`))" in JS
    for name in ("entry", "profile", "results", "survey"):
        section = HTML.split(f'id="screen-{name}"', 1)[1].split("</section>", 1)[0]
        assert "<h1" in section, name
