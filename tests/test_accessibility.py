"""Permanent accessibility guard (category 15). Every UI change must keep these passing.

These are static checks (markup rules and computed colour contrast). They catch only part of
WCAG; the browser audit and manual keyboard check in CLAUDE.md are still required.
"""
import re
from html.parser import HTMLParser
from pathlib import Path

import pytest

A11Y = pytest.mark.cat("15 נגישות")
STATIC = Path(__file__).resolve().parents[1] / "app" / "static"
HTML = (STATIC / "index.html").read_text(encoding="utf-8")
JS = (STATIC / "app.js").read_text(encoding="utf-8")
CSS = (STATIC / "styles.css").read_text(encoding="utf-8")
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}


# ---------------- a tiny DOM ----------------
class Node:
    def __init__(self, tag, attrs, parent):
        self.tag, self.attrs, self.parent, self.children = tag, dict(attrs), parent, []

    def walk(self):
        yield self
        for c in self.children:
            if isinstance(c, Node):
                yield from c.walk()

    def visible_name(self):
        """Text a screen reader would get: skips aria-hidden subtrees."""
        if self.attrs.get("aria-hidden") == "true":
            return ""
        return "".join(c if isinstance(c, str) else c.visible_name() for c in self.children).strip()


class Tree(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.root = self.cur = Node("root", [], None)
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        n = Node(tag, attrs, self.cur)
        self.cur.children.append(n)
        if tag not in VOID:
            self.cur = n

    def handle_endtag(self, tag):
        n = self.cur
        while n.parent and n.tag != tag:
            n = n.parent
        if n.parent:
            self.cur = n.parent

    def handle_data(self, data):
        self.cur.children.append(data)


NODES = list(Tree(HTML).root.walk())


def by_tag(*tags):
    return [n for n in NODES if n.tag in tags]


# ---------------- structure ----------------
@A11Y
def test_page_language_direction_and_title():
    """הדף ← lang=he, dir=rtl, וכותרת"""
    html = by_tag("html")[0]
    assert html.attrs.get("lang") == "he" and html.attrs.get("dir") == "rtl"
    assert by_tag("title")[0].visible_name()


@A11Y
def test_no_duplicate_ids():
    """אין שני אלמנטים עם אותו id (שובר תוויות וקוראי מסך)"""
    ids = [n.attrs["id"] for n in NODES if "id" in n.attrs]
    assert len(ids) == len(set(ids)), {i for i in ids if ids.count(i) > 1}


@A11Y
def test_no_media_or_documents_without_a_review():
    """אין וידאו, שמע או קובצי מסמכים. מי שמוסיף כאלה חייב כתוביות/מסמך נגיש ולעדכן את ההצהרה"""
    assert not by_tag("video", "audio", "iframe", "object", "embed")
    assert not re.search(r"href=\"[^\"]+\.(pdf|docx?|xlsx?|pptx?)\"", HTML + JS, flags=re.I)


@A11Y
def test_zoom_is_not_blocked():
    """viewport ← לא חוסם הגדלה"""
    assert "user-scalable=no" not in HTML and "maximum-scale" not in HTML


@A11Y
def test_skip_link_targets_main():
    """קישור דילוג ← מוביל ל-main"""
    assert 'class="skip-link" href="#main"' in HTML
    assert any(n.attrs.get("id") == "main" for n in by_tag("main"))


@A11Y
def test_every_screen_has_one_h1():
    """כל מסך ← כותרת ראשית אחת"""
    for section in [n for n in by_tag("section") if "screen" in n.attrs.get("class", "")]:
        assert sum(n.tag == "h1" for n in section.walk()) == 1, section.attrs.get("id")


@A11Y
def test_every_form_control_has_a_label():
    """כל שדה ← label, aria-label או label עוטף"""
    label_for = {n.attrs.get("for") for n in by_tag("label")}
    for n in by_tag("input", "select", "textarea"):
        if n.attrs.get("type") == "hidden" or "hidden" in n.attrs:
            continue
        p, wrapped = n.parent, False
        while p:
            wrapped, p = wrapped or p.tag == "label", p.parent
        assert n.attrs.get("aria-label") or n.attrs.get("id") in label_for or wrapped, n.attrs


@A11Y
def test_every_button_and_link_has_a_name():
    """כל כפתור וקישור ← שם שקורא מסך יכול להקריא (לא רק סמל)"""
    for n in by_tag("button", "a"):
        assert n.attrs.get("aria-label") or n.visible_name(), n.attrs


@A11Y
def test_images_have_alt():
    """כל תמונה ← alt"""
    assert all("alt" in n.attrs for n in by_tag("img"))


@A11Y
def test_icons_are_hidden_from_screen_readers():
    """כל סמל (Material Symbols), ב-HTML וב-JS ← aria-hidden"""
    for source in (HTML, JS):
        for tag in re.findall(r"<span[^>]*class=\"(?:[^\"]* )?ms(?: [^\"]*)?\"[^>]*>", source):
            assert 'aria-hidden="true"' in tag, tag


@A11Y
def test_no_positive_tabindex():
    """אין tabindex חיובי (שובר את סדר המקלדת)"""
    assert not re.search(r"tabindex=\"[1-9]", HTML + JS)


@A11Y
def test_clickable_things_are_real_controls():
    """אין onclick על div/span; לחיצה רק על כפתורים וקישורים"""
    assert not re.search(r"<(div|span|li)[^>]*\son(click|key)", HTML + JS)


@A11Y
def test_dialog_is_labelled():
    """חלון הפירוט ← aria-labelledby שמצביע על כותרת קיימת"""
    d = by_tag("dialog")[0]
    assert any(n.attrs.get("id") == d.attrs["aria-labelledby"] for n in NODES)


@A11Y
def test_login_fields_support_password_managers():
    """שדות התחברות ← autocomplete, בלי חסימת הדבקה ובלי CAPTCHA"""
    inputs = {n.attrs.get("id"): n.attrs for n in by_tag("input")}
    assert inputs["auth-username"]["autocomplete"] == "username"
    assert inputs["auth-password"]["autocomplete"] == "current-password"
    assert "new-password" in JS
    assert "onpaste" not in HTML and '"paste"' not in JS
    assert not re.search(r"recaptcha|hcaptcha|turnstile|g-recaptcha", (HTML + JS).lower())


@A11Y
def test_login_errors_are_announced_and_linked():
    """שגיאות התחברות ← role=alert, aria-describedby, וסימון aria-invalid"""
    assert 'id="auth-error" role="alert"' in HTML
    assert 'aria-describedby="username-hint username-error"' in HTML
    assert 'aria-describedby="password-hint password-error"' in HTML
    assert "aria-invalid" in JS


@A11Y
def test_login_form_never_puts_password_in_url():
    """טופס ההתחברות ← method=post"""
    form = next(n for n in by_tag("form") if n.attrs.get("id") == "auth-form")
    assert form.attrs.get("method") == "post"


@A11Y
def test_accessibility_statement_exists_and_is_reachable():
    """הצהרת נגישות ← קיימת, מקושרת מתחתית כל מסך, ומציינת תקן ומגבלות"""
    assert 'data-sheet="accessibility"' in HTML and "accessibility()" in JS
    statement = HTML[HTML.index('<template id="a11y-statement">'):HTML.index("</template>")]
    for must in ('ת"י 5568', "AA", "מה עדיין לא נבדק"):
        assert must in statement
    # the four items Kol Zchut lists as required content of an accessibility statement
    for heading in ("מה הנגשנו", "איך משתמשים באתר בצורה נגישה",
                    "מה לא הונגש, ואיך מקבלים את המידע בדרך אחרת", "פנייה בנושא נגישות"):
        assert f"<h3>{heading}</h3>" in statement, heading


@A11Y
def test_reduced_motion_and_focus_styles_exist():
    """CSS ← מכבד הפחתת תנועה ומגדיר סימון מיקוד"""
    assert "prefers-reduced-motion: reduce" in CSS and ":focus-visible { outline: 3px solid var(--focus)" in CSS


@A11Y
def test_accessibility_menu_has_every_option_and_keeps_it():
    """תפריט נגישות ← תשע האפשרויות, זמין בכל מסך, נשמר בדפדפן, ולכל אפשרות יש עיצוב"""
    menu = next(n for n in by_tag("dialog") if n.attrs.get("id") == "a11y-menu")
    keys = [n.attrs["data-a11y"] for n in menu.walk() if "data-a11y" in n.attrs]
    assert keys == ["links", "contrast", "text", "spacing", "font", "headings", "blackcursor", "bigcursor", "motion"]
    assert any(n.attrs.get("id") == "a11y-open" and n.attrs.get("aria-label") for n in by_tag("button"))
    for key in keys:
        assert f"[data-a11y-{key}" in CSS, key
    assert HTML.count("pension-a11y") == 1 and '"pension-a11y"' in JS


# ---------------- colour contrast, computed from the design tokens ----------------
def _tokens(selector):
    block = re.search(re.escape(selector) + r"\s*\{(.*?)\n\}", CSS, flags=re.S).group(1)
    return dict(re.findall(r"--([\w-]+):\s*(#[0-9a-fA-F]{6})", block))


LIGHT = _tokens(":root")
DARK = {**LIGHT, **_tokens(':root[data-theme="dark"]')}


def contrast(a, b):
    def lum(h):
        c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
        c = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
        return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
    hi, lo = sorted((lum(a), lum(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


TEXT_PAIRS = [(fg, bg) for fg, bgs in {
    "ink": ("surface", "canvas", "tile", "tile-2"),
    "ink-2": ("surface", "tile"),
    "muted": ("surface", "canvas", "tile", "tile-2"),
    "sky-ink": ("surface", "sky-bg", "tile"),
    "emerald": ("surface", "tile"),
    "emerald-ink": ("emerald-bg",),
    "amber-ink": ("amber-bg",),
    "danger-ink": ("danger-bg",),
}.items() for bg in bgs]
UI_PAIRS = [("focus", "surface"), ("focus", "canvas"), ("focus", "tile"), ("control-line", "surface")]


@A11Y
@pytest.mark.parametrize("theme", ["light", "dark"])
@pytest.mark.parametrize("fg,bg", TEXT_PAIRS)
def test_text_contrast(theme, fg, bg):
    """צבעי טקסט ← ניגודיות 4.5:1 לפחות, בבהיר ובכהה"""
    t = LIGHT if theme == "light" else DARK
    assert contrast(t[fg], t[bg]) >= 4.5, f"{fg} on {bg}: {contrast(t[fg], t[bg]):.2f}"


@A11Y
@pytest.mark.parametrize("theme", ["light", "dark"])
@pytest.mark.parametrize("fg,bg", UI_PAIRS)
def test_focus_and_field_border_contrast(theme, fg, bg):
    """סימון מיקוד ומסגרות שדות ← ניגודיות 3:1 לפחות"""
    t = LIGHT if theme == "light" else DARK
    assert contrast(t[fg], t[bg]) >= 3.0, f"{fg} on {bg}: {contrast(t[fg], t[bg]):.2f}"
