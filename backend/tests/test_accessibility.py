"""Permanent accessibility guard (category 15). Every UI change must keep these passing.

These are static checks (markup rules and computed colour contrast). They catch only part of
WCAG; the browser audit and manual keyboard check in CLAUDE.md are still required.
"""
import re
from html.parser import HTMLParser
from pathlib import Path

import pytest

A11Y = pytest.mark.cat("15 נגישות")
STATIC = Path(__file__).resolve().parents[2] / "frontend" / "static"
HTML = (STATIC / "index.html").read_text(encoding="utf-8")
MENU_JS = (STATIC / "a11y-menu.js").read_text(encoding="utf-8")
JS = "\n".join((STATIC / n).read_text(encoding="utf-8") for n in ("app.js", "race.js", "slider.js"))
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
    for source in (HTML, JS, MENU_JS):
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
TEXT_PAIRS += [("orange-ink", "surface"), ("orange-ink", "tile"), ("orange-ink", "orange-bg"), ("ink", "orange-bg"), ("ink-2", "orange-bg"),
               ("ink", "peach"), ("ink-2", "peach"), ("on-orange", "orange-btn"), ("on-orange", "orange-hover")]
UI_PAIRS = [("focus", "surface"), ("focus", "canvas"), ("focus", "tile"), ("control-line", "surface")]


HIGH = {**DARK, **_tokens(':root[data-contrast="high"][data-theme]')}
THEMES = {"light": LIGHT, "dark": DARK, "high": HIGH}


@A11Y
@pytest.mark.parametrize("theme", ["light", "dark", "high"])
@pytest.mark.parametrize("fg,bg", TEXT_PAIRS)
def test_text_contrast(theme, fg, bg):
    """צבעי טקסט ← ניגודיות 4.5:1 לפחות, בבהיר, בכהה ובניגודיות גבוהה"""
    t = THEMES[theme]
    assert contrast(t[fg], t[bg]) >= 4.5, f"{fg} on {bg}: {contrast(t[fg], t[bg]):.2f}"


@A11Y
@pytest.mark.parametrize("theme", ["light", "dark", "high"])
@pytest.mark.parametrize("fg,bg", UI_PAIRS)
def test_focus_and_field_border_contrast(theme, fg, bg):
    """סימון מיקוד ומסגרות שדות ← ניגודיות 3:1 לפחות"""
    t = THEMES[theme]
    assert contrast(t[fg], t[bg]) >= 3.0, f"{fg} on {bg}: {contrast(t[fg], t[bg]):.2f}"


# ---------------- accessibility menu ----------------
OPTIONS = ["links", "contrast", "text", "spacing", "font", "headings", "blackCursor", "bigCursor", "motion"]
MENU_BUTTONS = [n for n in NODES if n.tag == "button" and "data-a11y-opt" in n.attrs]


@A11Y
def test_menu_has_every_option_once():
    """תפריט הנגישות ← כל תשע האפשרויות, כל אחת פעם אחת"""
    assert [n.attrs["data-a11y-opt"] for n in MENU_BUTTONS] == OPTIONS
    for key in OPTIONS:
        assert key in MENU_JS, key


@A11Y
def test_menu_toggles_expose_state_in_words_and_aria():
    """כל מתג בתפריט ← aria-pressed ומלל מצב, ולא רק צבע"""
    for n in MENU_BUTTONS:
        assert any(isinstance(c, Node) and c.attrs.get("class") == "s" and c.visible_name() for c in n.children)
        assert ("aria-pressed" in n.attrs) == (n.attrs["data-a11y-opt"] != "text")


@A11Y
def test_menu_is_reachable_from_side_tab_and_keyboard():
    """תפריט ← לשונית בצד המסך, Alt+A (לפי מקש פיזי, עובד גם במקלדת עברית), ו-AltGr לא מפעיל"""
    opener = next(n for n in NODES if n.attrs.get("id") == "a11y-open")
    assert opener.attrs["aria-keyshortcuts"] == "Alt+A" and opener.attrs["aria-label"]
    assert 'e.code !== "KeyA"' in MENU_JS and "e.ctrlKey" in MENU_JS


@A11Y
def test_menu_has_reset_statement_link_and_own_announcer():
    """תפריט ← איפוס, קישור להצהרה, והכרזה לקורא מסך בתוך החלון"""
    menu = next(n for n in NODES if n.attrs.get("id") == "a11y-menu")
    inside = list(menu.walk())
    assert any(n.attrs.get("id") == "a11y-reset" for n in inside)
    assert any(n.attrs.get("data-sheet") == "accessibility" for n in inside)
    assert any(n.attrs.get("role") == "status" for n in inside)


@A11Y
def test_menu_preferences_apply_before_first_paint():
    """הקובץ של התפריט ← נטען ב-head בלי defer, כדי שההעדפות יחולו לפני הציור הראשון"""
    tag = re.search(r"<script[^>]*a11y-menu\.js[^>]*>", HTML).group(0)
    assert "defer" not in tag and HTML.index(tag) < HTML.index("</head>")


@A11Y
def test_paused_animations_also_stop_scripted_motion():
    """'עצירת אנימציות' ← משפיעה גם על הגרף ועל גלילה חלקה בקוד"""
    assert 'dataset.motion === "off"' in JS


@A11Y
def test_menu_is_described_in_the_statement():
    """הצהרת הנגישות ← מתארת את התפריט ואיך פותחים אותו"""
    statement = HTML[HTML.index('<template id="a11y-statement">'):HTML.index("</template>")]
    assert "תפריט נגישות" in statement and "Alt" in statement


@A11Y
def test_side_tab_is_early_in_keyboard_order():
    """לשונית הנגישות ← הפריט השני ב-Tab, מיד אחרי קישור הדילוג (ולא בסוף העמוד)"""
    focusable = [n for n in NODES if n.tag in ("a", "button", "input", "textarea", "select")]
    assert focusable[0].attrs.get("class") == "skip-link"
    assert focusable[1].attrs.get("id") == "a11y-open"


@A11Y
def test_side_tab_does_not_cover_content():
    """לשונית קבועה בצד ← לתוכן נשמר רווח באותו צד במסכים צרים"""
    assert re.search(r"\.a11y-open \{[^}]*position: fixed", CSS)
    assert re.search(r"@media \(max-width: \d+px\) \{[^@]*main\.shell[^@]*padding-left", CSS)


@A11Y
def test_chart_can_shrink():
    """הגרף ← יכול להתכווץ, כדי שלא תהיה גלילה לצדדים בטקסט מוגדל"""
    assert ".chart-box canvas { max-width: 100% !important; }" in CSS


# ---------------- icon font and mascot ----------------
@A11Y
def test_every_icon_is_in_the_local_icon_font():
    """כל סמל שבשימוש ← קיים בגופן המקומי, אחרת מוצגת מילה באנגלית במקום סמל"""
    available = set((STATIC / "fonts" / "icons.txt").read_text(encoding="utf-8").split())
    used = set(re.findall(r'class="[^"]*\bms\b[^"]*"[^>]*>([a-z][a-z0-9_]+)<', HTML + JS + MENU_JS))
    used |= set(re.findall(r'tilebtn|t\("\w+", "([a-z_]+)"', JS)) - {""}
    used |= set(re.findall(r'"([a-z_]+)"', " ".join(re.findall(r"STEP_ICON = .*|textContent = (?:dark|done) \?.*", JS))))
    assert used and used <= available, used - available


@A11Y
def test_mascot_can_be_moved_without_dragging_and_respects_motion():
    """הסנאי ← כפתור עם שם, זז גם במקלדת, ועוצר עם 'עצירת אנימציות'"""
    m = next(n for n in NODES if n.attrs.get("id") == "mascot")
    assert m.tag == "button" and m.attrs.get("aria-label")
    js = (STATIC / "mascot.js").read_text(encoding="utf-8")
    assert "ArrowLeft" in js and 'dataset.motion === "off"' in js and "prefers-reduced-motion" in js

@A11Y
def test_mascot_tour_stops_when_it_should_and_never_takes_focus():
    """הסנאי עובר בין חלקי המסך ← עוצר בתנועה מופחתת, בחלון פתוח, בריחוף/מיקוד ואחרי שהמשתמש הזיז אותו, ולא מזיז מיקוד"""
    js = (STATIC / "mascot.js").read_text(encoding="utf-8")
    loop = js[js.index("setInterval"):]
    assert "still()" in loop and "dialog[open]" in loop and ":hover, :focus-visible" in loop and "pausedUntil" in loop
    assert ".focus(" not in js and "aria-live" not in js and "announce(" not in js
    assert ".mascot.travel" in CSS

@A11Y
def test_mascot_walks_to_clicks_without_stealing_focus_or_acting_in_windows():
    """הסנאי הולך אל מה שלוחצים ← לא בתנועה מופחתת ולא בחלון פתוח, לא מכסה את הכפתור, ולא נוגע במיקוד"""
    js = (STATIC / "mascot.js").read_text(encoding="utf-8")
    click = js[js.index('document.addEventListener("click"'):]
    assert "still()" in click and 'closest("dialog' in click and "el.contains(e.target)" in click
    assert "spotBeside" in js and "[r.left - w - gap, cy]" in js
    assert ".focus(" not in js
    assert "m-foot-l" in HTML and "@keyframes m-step" in CSS and "scale: -1 1" in CSS

@A11Y
def test_fee_slider_is_a_real_labelled_range_with_a_text_alternative():
    """המחוון ← שדה range אמיתי עם label ו-aria-valuetext, טבלה כחלופה לגרף, כפתורי דילוג, ובלי לקחת מיקוד"""
    js = (STATIC / "slider.js").read_text(encoding="utf-8")
    assert 'type="range"' in js and 'for="fs-range"' in js and "aria-valuetext" in js
    assert "chart-data" in js and 'data-at="0"' in js and "reducedMotion()" in js
    assert ".focus(" not in js and "onclick" not in js
    assert "sweeping = false" in js            # the invitation stops the moment the user touches the slider
    assert "SLIDER_SWEEP_MS = 2400" in js      # short enough not to need a pause control (WCAG 2.2.2)
