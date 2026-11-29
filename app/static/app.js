"use strict";

const $ = (s) => document.querySelector(s);
const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const ils = (x) => `₪${Math.round(x).toLocaleString("he-IL")}`;
const pct = (x) => `${Number(x).toFixed(2)}%`;
const N = (s) => `<span class="num">${s}</span>`;
const period = (p) => (p ? `${String(p).slice(4)}/${String(p).slice(0, 4)}` : "—");
const dateHe = (iso) => (iso ? new Date(iso).toLocaleDateString("he-IL") : "—");
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const fmtCalc = (c) => (c.unit === "ILS" ? ils(c.value) : pct(c.value));

const CERT = { 1: ["ודאות גבוהה", "pill-emerald"], 2: ["ודאות בינונית: כדאי לבדוק", "pill-amber"], 3: ["אין מספיק מידע", "pill-danger"] };
const RISK = { low: ["סיכון נמוך", "pill-emerald"], high: ["סיכון גבוה יותר", "pill-amber"] };
const SUB = { entry: "כניסה", profile: "פרופיל", results: "תוצאות וניתוח", survey: "שאלון משוב" };
// Plain-language definitions. Opened from inline "?" terms and listed in the glossary window.
const GLOSSARY = {
  deposit_fee: { title: "דמי ניהול מהפקדות",
    body: "כל חודש מופקד כסף לפנסיה שלך (חלק ממך וחלק מהמעסיק). הקרן לוקחת אחוז מכל הפקדה כזו, לפני שהכסף נכנס לחיסכון.",
    example: "דוגמה: אם דמי הניהול מההפקדות הם 2%, אז מכל 1,000 ₪ שמופקדים, 20 ₪ הולכים לקרן ו-980 ₪ נכנסים לחיסכון." },
  accumulation_fee: { title: "דמי ניהול מצבירה",
    body: "\"צבירה\" היא כל הכסף שכבר נצבר בחשבון הפנסיה שלך. פעם בשנה הקרן לוקחת אחוז קטן מהסכום הזה. ככל שהחיסכון גדל, גם הסכום בשקלים גדל.",
    example: "דוגמה: אם דמי הניהול מהצבירה הם 0.30% לשנה, אז מכל 100,000 ₪ בחשבון הקרן לוקחת 300 ₪ בשנה." },
  pension_fund: { title: "קרן פנסיה",
    body: "גוף שמנהל את הכסף שאתה ומעסיקך מפקידים לפנסיה, משקיע אותו, ובפרישה משלם לך קצבה חודשית. הקרן גובה על כך דמי ניהול." },
  comprehensive_fund: { title: "קרן פנסיה חדשה מקיפה",
    body: "סוג הקרן הנפוץ ביותר לשכירים בישראל. היא כוללת גם חיסכון לקצבה בפרישה וגם ביטוח למקרה של נכות או פטירה (לשאירים)." },
  market_average: { title: "ממוצע שנגבה בפועל",
    body: "כל קרן גובה דמי ניהול שונים מעמיתים שונים. \"הממוצע שנגבה\" הוא מה שהקרן גבתה בממוצע מכל העמיתים שלה. זה לא מחיר שהקרן הציעה לך אישית.",
    example: "לכן אי אפשר לדעת מראש אם תקבל בדיוק את התנאים האלה. כדי לדעת, צריך לפנות לקרן ולבקש הצעה." },
  real_return: { title: "הנחות החישוב ותשואה ריאלית",
    body: "אף אחד לא יודע כמה הכסף ירוויח בשנים הבאות. לכן אנחנו מציגים שלושה תרחישים של תשואה (נמוך, בינוני, גבוה) כהנחות להמחשה. \"תשואה ריאלית\" היא התשואה אחרי ניכוי עליית המחירים, כך שהסכומים מוצגים בכוח הקנייה של היום." },
  scenario: { title: "מה זה תרחיש?",
    body: "תרחיש הוא \"מה היה קורה אם\". למשל, מה יהיה החיסכון בפרישה אם הכסף ירוויח בממוצע 2% בשנה (שמרני), 3.5% (מרכזי) או 5% (אופטימי). אלה הנחות להמחשה ולא תחזית." },
  certainty: { title: "מה זה רמת ודאות?",
    body: "רמת הוודאות אומרת עד כמה אפשר לסמוך על המספרים. \"ודאות בינונית\" אומרת שהממצא מבוסס על ממוצעים בשוק ולא על הצעה אישית מהקרן, ולכן זו סיבה לבדוק, ולא סיבה להחליט.",
    example: "ודאות גבוהה תהיה רק כשיש נתונים מאומתים שמתאימים בדיוק לך, למשל הצעה בכתב מהקרן. בגרסה הזו אין כאלה." },
  risk_level: { title: "מה זה רמת סיכון של פעולה?",
    body: "זה לא סיכון בהשקעה. זה כמה אפשר להיפגע אם תעשה את הפעולה. לבקש מהקרן הנוכחית להוזיל דמי ניהול הוא סיכון נמוך: אין מה להפסיד. לעבור לקרן אחרת הוא סיכון גבוה יותר: זה עלול להשפיע על הביטוח ועל תנאים אחרים, ולכן כדאי לבדוק היטב ולהתייעץ עם יועץ פנסיוני מורשה." },
  pensia_net: { title: "פנסיה-נט",
    body: "מאגר ציבורי של רשות שוק ההון על קרנות הפנסיה בישראל: דמי ניהול ממוצעים, גודל הקרנות ותשואות. הנתונים בדמו נלקחו משם." },
};
const SURVEY_DEFAULTS = { q1: "new", q2: "4", q3: "yes", q3a: ["fund", "advisor"], q4: "4", q5: "רציתי לדעת מה הקרן הנוכחית שלי מציעה בפועל, ולא רק מה הממוצע." };

const state = { user: null, profile: null, source: null, sources: null, result: null, chart: null, unlocked: new Set(["entry"]),
  chat: { state: null, log: [], quick: [], summary: null } };

// Per-tab persistence only (never sent to the server for storage). Keyed by account, so one
// user never sees another's profile in the same browser.
const STORE_KEY = "pension-demo-v1";
const userKey = (base) => `${base}:${(state.user || "").toLocaleLowerCase()}`;
function save() {
  try {
    sessionStorage.setItem(userKey(STORE_KEY), JSON.stringify({ profile: state.profile, source: state.source, chat: state.chat }));
  } catch { /* storage unavailable: the app still works for this page view */ }
}
function load() {
  try { return JSON.parse(sessionStorage.getItem(userKey(STORE_KEY)) || "null"); } catch { return null; }
}

// ---------------- accessibility helpers ----------------
const reducedMotion = () => !!window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches;
const scrollMode = () => (reducedMotion() ? "auto" : "smooth");
// One polite live region: screen readers hear only what is new, not a whole re-rendered list.
function announce(text) {
  const el = $("#announcer");
  el.textContent = "";
  setTimeout(() => { el.textContent = text; }, 60);
}
function focusEl(el) {
  if (!el) return;
  if (!el.matches("button, input, textarea, select, a[href], [tabindex]")) el.setAttribute("tabindex", "-1");
  el.focus({ preventScroll: true });
}

async function getJSON(url, opts) {
  const r = await fetch(url, opts);
  if (r.status === 401 && state.user) {
    state.user = null;
    showAuth("login", "החיבור לחשבון הסתיים. צריך להיכנס שוב.");
  }
  let body = null;
  try { body = await r.json(); } catch { /* handled below */ }
  if (!r.ok && !(body && body.status)) throw new Error(`שגיאת שרת (${r.status})`);
  return body;
}

// ---------------- theme (light / dark) ----------------
// The initial theme is applied by an inline script in index.html; this only handles the toggle.
function currentTheme() { return document.documentElement.dataset.theme === "dark" ? "dark" : "light"; }
function applyTheme(t, { persist = true } = {}) {
  document.documentElement.dataset.theme = t;
  if (persist) { try { localStorage.setItem("pension-theme", t); } catch { /* storage unavailable: theme applies for this page view */ } }
  const btn = $("#theme-toggle");
  if (btn) {
    const dark = t === "dark";
    btn.setAttribute("aria-pressed", String(dark));
    const label = dark ? "מעבר למצב בהיר" : "מעבר למצב כהה";
    btn.setAttribute("aria-label", label);
    btn.title = label;
    btn.querySelector(".ms").textContent = dark ? "light_mode" : "dark_mode";
  }
  const on = document.querySelector("#scen-card .seg .on");
  if (state.chart && on) drawChart(on.dataset.sc);   // chart colours are read from the theme tokens
}

// ---------------- account: sign up / sign in ----------------
const APP_TITLE = "בודק דמי ניהול – אבטיפוס";
const AUTH_MODES = {
  register: { title: "יצירת חשבון", intro: "כדי להיכנס לאתר צריך ליצור שם משתמש וסיסמה.", submit: "יצירת חשבון וכניסה", url: "/api/auth/register" },
  login: { title: "כניסה לחשבון", intro: "כניסה עם שם המשתמש והסיסמה שיצרת.", submit: "כניסה", url: "/api/auth/login" },
};
let authMode = "register";
let authBusy = false;

function clearAuthError() {
  $("#auth-error").hidden = true;
  $("#auth-error").textContent = "";
  for (const id of ["auth-username", "auth-password", "auth-confirm"]) {
    const el = $(`#${id}`);
    el.removeAttribute("aria-invalid");
    const hint = $(`#${id}-hint`);
    if (hint) el.setAttribute("aria-describedby", hint.id); else el.removeAttribute("aria-describedby");
  }
}

// The error is written in text, linked to its field, and focus moves to that field.
function authError(message, field) {
  clearAuthError();
  $("#auth-error").textContent = message;
  $("#auth-error").hidden = false;
  const el = field && $(`#auth-${field}`);
  if (!el) return;
  el.setAttribute("aria-invalid", "true");
  el.setAttribute("aria-describedby", [el.getAttribute("aria-describedby"), "auth-error"].filter(Boolean).join(" "));
  el.focus();
}

function setAuthMode(mode) {
  authMode = mode;
  const m = AUTH_MODES[mode], reg = mode === "register";
  $("#auth-title").textContent = m.title;
  $("#auth-intro").textContent = m.intro;
  $("#auth-submit").textContent = m.submit;
  $("#auth-confirm-field").hidden = !reg;
  $("#auth-password").setAttribute("autocomplete", reg ? "new-password" : "current-password");
  $("#auth-password-hint").hidden = !reg;
  $("#auth-username-hint").hidden = !reg;
  document.querySelectorAll("[data-auth-mode]").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.authMode === mode)));
  $("#appbar-sub").textContent = m.title;
  document.title = `${m.title} – ${APP_TITLE}`;
  clearAuthError();
}

function showAuth(mode, message) {
  if ($("#sheet").open) $("#sheet").close();
  document.querySelectorAll(".screen").forEach((s) => (s.hidden = true));
  $("#bottomnav").hidden = true;
  $("#btn-logout").hidden = true;
  $("#auth").hidden = false;
  setAuthMode(mode);
  if (message) authError(message);
  focusEl($("#auth-title"));
}

async function submitAuth(e) {
  e.preventDefault();
  if (authBusy) return;
  const username = $("#auth-username").value.trim();
  const password = $("#auth-password").value;
  if (!username) return authError("צריך למלא שם משתמש.", "username");
  if (!password) return authError("צריך למלא סיסמה.", "password");
  if (authMode === "register" && password !== $("#auth-confirm").value) return authError("שתי הסיסמאות לא זהות.", "confirm");
  authBusy = true;
  clearAuthError();
  announce("בודק את הפרטים…");
  let r, body = null;
  try {
    r = await fetch(AUTH_MODES[authMode].url, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ username, password }) });
    body = await r.json();
  } catch { /* handled below */ }
  authBusy = false;
  if (!r || !body) return authError("לא ניתן להתחבר לשרת. אפשר לנסות שוב.");
  if (!r.ok) return authError(body.error || `שגיאת שרת (${r.status})`, body.field);
  // A fresh page after a session ended, so no state from an earlier account stays in memory.
  if (startedFor && startedFor !== body.username) { location.reload(); return; }
  $("#auth-form").reset();
  enterSite(body.username);
}

let startedFor = null;
function enterSite(username) {
  state.user = username;
  $("#auth").hidden = true;
  $("#bottomnav").hidden = false;
  $("#btn-logout").hidden = false;
  go("entry");
  announce(`נכנסת לחשבון ${username}`);
  if (!startedFor) { startedFor = username; startApp(); }
}

async function logout() {
  try { await fetch("/api/auth/logout", { method: "POST" }); } catch {
    announce("היציאה נכשלה. אפשר לנסות שוב.");
    return;
  }
  try { sessionStorage.removeItem(userKey(STORE_KEY)); } catch {}
  location.reload();
}

function bindAuth() {
  $("#auth-form").addEventListener("submit", submitAuth);
  document.querySelectorAll("[data-auth-mode]").forEach((b) => b.addEventListener("click", () => setAuthMode(b.dataset.authMode)));
  $("#auth-show").addEventListener("change", (e) => {
    for (const id of ["auth-password", "auth-confirm"]) $(`#${id}`).type = e.target.checked ? "text" : "password";
  });
  $("#btn-logout").addEventListener("click", logout);
}

// ---------------- accessibility statement ----------------
function openStatement() {
  const li = (a) => `<ul class="mini-list">${a.map((x) => `<li>${x}</li>`).join("")}</ul>`;
  openSheet("הצהרת נגישות", `
    <p>האתר הוא אבטיפוס לימודי. ההתאמות נעשו לפי הדרישות המתוארות באתר <a href="https://www.kolzchut.org.il/he/הנגשת_אתרי_אינטרנט_ואפליקציות_לאנשים_עם_מוגבלות" target="_blank" rel="noopener">כל-זכות: הנגשת אתרי אינטרנט</a>: תקנות שוויון זכויות לאנשים עם מוגבלות (התאמות נגישות לשירות), תשע"ג-2013, ותקן ישראלי 5568 חלק 1. היעד הוא רמה AA.</p>
    <p><b>האתר עדיין לא נבדק על ידי מורשה נגישות, ולכן איננו מצהירים שהוא עומד בתקן במלואו.</b></p>
    <h3>מה הותאם</h3>
    ${li(["הפעלה במקלדת בלבד, קישור דילוג לתוכן וסימון ברור של המיקוד", "כותרות, אזורי עמוד ותוויות לשדות, והודעות שמוקראות לקורא מסך", "העברת המיקוד כשמחליפים מסך", "ניגודיות צבעים במצב בהיר ובמצב כהה", "טופס הרשמה וכניסה בלי חידות ובלי הגבלת זמן, עם אפשרות להדביק ולהציג את הסיסמה", "טבלה כחלופה לגרף, וקו מקווקו להבחנה שלא תלויה בצבע", "צמצום תנועה לפי הגדרת המכשיר"])}
    <h3>איך מפעילים</h3>
    ${li(["Tab ו-Shift+Tab: מעבר בין רכיבים", "Enter או רווח: הפעלת כפתור", "Esc: סגירת חלון", "Ctrl יחד עם + או −: הגדלה והקטנה של התצוגה", "הכפתור בראש העמוד מחליף בין מצב בהיר לכהה, והבחירה נשמרת בדפדפן"])}
    <h3>מה עדיין לא נבדק או לא הונגש</h3>
    ${li(["לא בוצעה בדיקה עם קורא מסך (למשל NVDA או VoiceOver) ולא עם משתמשים עם מוגבלות", "אתרים חיצוניים שאליהם יש קישורים אינם בשליטתנו", "עדיין לא הוגדרה דרך חלופית לקבלת המידע"])}
    <h3>דיווח על בעיית נגישות</h3>
    <p>שם ופרטי הקשר של האחראים לנגישות: <b>טרם הוגדרו</b>. יש להשלים אותם לפני שהאתר ניתן לציבור.</p>
    <p>לפי כל-זכות, אחרי שמודיעים למפעיל אתר על ליקוי נגישות יש לו 60 ימים לתקן. אפשר לפנות גם לנציבות שוויון זכויות לאנשים עם מוגבלות: *6763.</p>
    <p class="fine">ההצהרה עודכנה בתאריך 29.11.2026.</p>`);
}

// ---------------- navigation ----------------
function go(name) {
  if (!state.unlocked.has(name)) return;
  document.querySelectorAll(".screen").forEach((s) => (s.hidden = s.id !== `screen-${name}`));
  document.querySelectorAll(".bottomnav button").forEach((b) => {
    b.classList.toggle("on", b.dataset.goto === name);
    if (b.dataset.goto === name) b.setAttribute("aria-current", "page"); else b.removeAttribute("aria-current");
  });
  $("#appbar-sub").textContent = SUB[name];
  document.title = `${SUB[name]} – ${APP_TITLE}`;
  window.scrollTo({ top: 0 });
  focusEl(document.querySelector(`#screen-${name} h1`));
}
function unlock(name) {
  state.unlocked.add(name);
  const b = document.querySelector(`.bottomnav button[data-goto="${name}"]`);
  if (b) b.disabled = false;
}
function lock(name) {
  state.unlocked.delete(name);
  const b = document.querySelector(`.bottomnav button[data-goto="${name}"]`);
  if (b) b.disabled = true;
}

// A new profile invalidates every downstream screen.
async function applyProfile(raw, source, { silent = false } = {}) {
  const clean = { ...raw };
  delete clean.derived; delete clean.validation_errors;
  let p;
  try {
    p = await getJSON("/api/profile/preview", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ profile: clean }) });
  } catch {
    p = { ...clean, derived: {}, validation_errors: ["לא ניתן לבדוק את הפרופיל מול השרת"] };
  }
  state.profile = p;
  state.source = source;
  state.result = null;
  if (state.chart) { state.chart.destroy(); state.chart = null; }
  $("#results").innerHTML = "";
  $("#results-empty").hidden = false;
  $("#btn-to-results").hidden = true;
  $("#analyze-error").hidden = true;
  lock("results"); lock("survey");
  renderProfile();
  renderSurvey();
  unlock("profile");
  $("#entry-next").hidden = false;
  $("#entry-next-text").textContent = source === "demo"
    ? "נטען פרופיל ההדגמה של עידו. הנתונים לא נשלפו ממאגר ממשלתי או מקרן פנסיה."
    : `נוצר פרופיל מהשיחה (${p.name}). הנתונים לא אומתו מול מקור כלשהו.`;
  save();
  if (!silent) {
    $("#entry-next").scrollIntoView({ behavior: scrollMode(), block: "center" });
    focusEl($("#entry-next-title"));
    announce(`הפרופיל מוכן. ${$("#entry-next-text").textContent}`);
  }
}

// ---------------- 1. entry ----------------
function setStatus(key, done, text, pillText, pillCls) {
  const li = document.querySelector(`#entry-status li[data-k="${key}"]`);
  li.classList.toggle("done", done);
  li.querySelector(".st").textContent = done ? "check_circle" : "error";
  if (text) li.querySelector(".grow").innerHTML = text;
  const p = li.querySelector(".pill");
  p.className = `pill ${pillCls}`;
  p.textContent = pillText;
}

async function connect() {
  const btn = $("#btn-connect");
  btn.disabled = true;
  btn.innerHTML = '<span class="ms" aria-hidden="true">progress_activity</span> טוען…';
  const t0 = Date.now();
  let demo;
  try {
    [demo, state.sources] = await Promise.all([getJSON("/api/profile"), getJSON("/api/sources")]);
  } catch (e) {
    btn.disabled = false;
    btn.innerHTML = '<span class="ms" aria-hidden="true">sync</span> נסה שוב';
    setStatus("profile", false, null, "נכשל", "pill-danger");
    announce("טעינת פרופיל ההדגמה נכשלה");
    return;
  }
  await sleep(Math.max(0, 1100 - (Date.now() - t0)));
  setStatus("profile", true, "טעינת פרופיל ההדגמה (מוגדר מראש)", "הושלם", "pill-emerald");
  await sleep(400);
  const snap = state.sources?.snapshot;
  const last = state.sources?.manifest?.last_attempt;
  if (snap) {
    const failed = last?.status === "failed";
    setStatus("market", true,
      `נתוני שוק: פנסיה-נט · תקופה ${period(snap.latest_report_period)} · נאסף ${dateHe(snap.collected_at)}`,
      failed ? "רענון אחרון נכשל" : "זמין", failed ? "pill-amber" : "pill-emerald");
  } else {
    setStatus("market", false, "נתוני שוק: לא נמצא מאגר מקומי", "חסר", "pill-danger");
  }
  btn.disabled = false;
  btn.innerHTML = '<span class="ms" aria-hidden="true">check</span> נטען – לטעינה מחדש לחץ שוב';
  await applyProfile(demo, "demo");
}

// ---------------- 1b. chat ----------------
function renderChat() {
  const log = $("#chat-log");
  log.innerHTML = state.chat.log.map((m) => {
    if (m.who === "summary") {
      const rows = m.rows.map((r) => `<div class="row"><span class="k">${esc(r.label)}</span><span class="v${r.missing ? " miss" : ""}">${esc(r.value)}</span>${m.final ? "" : `<button type="button" data-edit="${esc(r.label)}" aria-label="תיקון: ${esc(r.label)}">תיקון</button>`}</div>`).join("");
      return `<div class="summary" role="group" aria-label="סיכום הפרופיל">${rows}</div>`;
    }
    return `<div class="msg ${m.who}${m.err ? " err" : ""}"><span class="sr-only">${m.who === "user" ? "את/ה: " : "המערכת: "}</span>${esc(m.text)}</div>`;
  }).join("");
  $("#chat-quick").innerHTML = state.chat.quick.map((q) =>
    `<button type="button" class="chip${q === "אישור ויצירת פרופיל" ? " primary" : ""}" data-q="${esc(q)}">${esc(q)}</button>`).join("")
    + (state.chat.state?.phase !== "done" && state.chat.state?.current === "name" ? `<button type="button" class="chip" data-demo="1">טען את פרופיל ההדגמה (עידו)</button>` : "");
  log.scrollTop = log.scrollHeight;
}

async function chatSend(text) {
  if (text) state.chat.log.push({ who: "user", text });
  state.chat.quick = [];
  state.chat.log.push({ who: "bot", text: "…", typing: true });
  renderChat();
  $("#chat-text").disabled = true;
  let turn;
  try {
    turn = await getJSON("/api/interview", { method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ state: state.chat.state, message: text || null }) });
  } catch (e) {
    state.chat.log.pop();
    state.chat.log.push({ who: "bot", text: `השיחה נכשלה: ${e.message}. אפשר לנסות שוב.`, err: true });
    $("#chat-text").disabled = false;
    renderChat();
    announce(`השיחה נכשלה: ${e.message}. אפשר לנסות שוב.`);
    return;
  }
  state.chat.log.pop();
  await sleep(250);
  if (text === "התחל מחדש") state.chat.log = [];
  state.chat.state = turn.state;
  for (const m of turn.messages) state.chat.log.push({ who: "bot", text: m });
  // keep only the latest summary in the log
  state.chat.log = state.chat.log.filter((m) => m.who !== "summary");
  if (turn.summary) state.chat.log.push({ who: "summary", rows: turn.summary, final: !!turn.profile });
  state.chat.quick = turn.quick_replies || [];
  $("#chat-text").disabled = turn.state.phase === "done";
  $("#chat-text").placeholder = turn.state.phase === "done" ? "הפרופיל נוצר" : "כתוב/י תשובה…";
  renderChat();
  save();
  announce(turn.messages.join(" "));
  if (turn.profile) await applyProfile(turn.profile, "chat");
  else if (text) $("#chat-text").focus({ preventScroll: true }); // not on first load: focus stays on the heading
}

function bindChat() {
  $("#chat-form").addEventListener("submit", (e) => {
    e.preventDefault();
    const t = $("#chat-text").value.trim();
    if (!t || $("#chat-text").disabled) return;
    $("#chat-text").value = "";
    chatSend(t);
  });
  $("#chat-quick").addEventListener("click", (e) => {
    const b = e.target.closest("button");
    if (!b) return;
    if (b.dataset.demo) { $("#btn-connect").scrollIntoView({ behavior: scrollMode(), block: "center" }); connect(); return; }
    chatSend(b.dataset.q);
  });
  $("#chat-log").addEventListener("click", (e) => {
    const b = e.target.closest("button[data-edit]");
    if (b) chatSend(`לתקן: ${b.dataset.edit}`);
  });
}

// ---------------- avatar (נשמר רק בדפדפן) ----------------
const AVATAR_KEY = "pension-avatar";
function showAvatar(url) {
  $("#avatar-img").hidden = !url;
  if (url) $("#avatar-img").src = url;
  $("#avatar-remove").hidden = !url;
}
function loadAvatar() {
  try { showAvatar(localStorage.getItem(userKey(AVATAR_KEY))); } catch { showAvatar(null); }
}
function initAvatar() {
  $("#avatar-btn").addEventListener("click", () => $("#avatar-file").click());
  $("#avatar-remove").addEventListener("click", () => {
    try { localStorage.removeItem(userKey(AVATAR_KEY)); } catch {}
    $("#avatar-file").value = "";
    showAvatar(null);
    $("#avatar-btn").focus(); // the remove button just disappeared
    announce("התמונה הוסרה");
  });
  $("#avatar-file").addEventListener("change", (e) => {
    const f = e.target.files[0];
    if (!f) return;
    if (!f.type.startsWith("image/")) { alert("יש לבחור קובץ תמונה."); return; }
    const img = new Image();
    const src = URL.createObjectURL(f);
    img.onload = () => {
      const S = 256, c = document.createElement("canvas");
      c.width = c.height = S;
      const m = Math.min(img.width, img.height);
      c.getContext("2d").drawImage(img, (img.width - m) / 2, (img.height - m) / 2, m, m, 0, 0, S, S);
      URL.revokeObjectURL(src);
      const url = c.toDataURL("image/jpeg", 0.85);
      try { localStorage.setItem(userKey(AVATAR_KEY), url); } catch {}
      showAvatar(url);
      announce("התמונה עודכנה");
    };
    img.onerror = () => { URL.revokeObjectURL(src); alert("לא ניתן לקרוא את התמונה."); };
    img.src = src;
  });
}

// ---------------- 2. profile ----------------
function renderProfile() {
  const p = state.profile;
  const d = p.derived || {};
  const has = (v) => v !== null && v !== undefined && v !== "";
  const MISSING = "חסר";
  $("#p-name").textContent = p.name || "משתמש/ת";
  const fam = [has(p.age) ? `גיל ${p.age}` : null,
    has(p.marital_status) ? p.marital_status + (has(p.spouse_age) ? ` (בן/בת זוג בגיל ${p.spouse_age})` : "") : null,
    has(p.children) ? `${p.children} ילדים` : null].filter(Boolean);
  $("#p-family").textContent = fam.join(" | ") || "פרטים אישיים לא הוזנו";
  $("#p-ret").textContent = has(p.planned_retirement_age) ? `גיל ${p.planned_retirement_age}` : MISSING;
  $("#p-ret-in").textContent = has(d.years_to_retirement) ? `בעוד ${d.years_to_retirement} שנים` : "";
  $("#p-salary").textContent = has(p.gross_monthly_salary) ? ils(p.gross_monthly_salary) : MISSING;
  $("#p-reason").textContent = p.reason || "—";
  $("#p-balance").textContent = has(p.accumulated_balance) ? ils(p.accumulated_balance) : MISSING;
  $("#p-deposit").textContent = has(d.monthly_deposit) ? ils(d.monthly_deposit) : "—";
  $("#p-deposit-note").textContent = has(d.contribution_rate) ? `${(d.contribution_rate * 100).toFixed(1)}% מהשכר (עובד + מעביד + פיצויים)` : "";
  $("#p-acc").textContent = has(p.accumulation_fee_pct) ? pct(p.accumulation_fee_pct) : MISSING;
  $("#p-dep").textContent = has(p.deposit_fee_pct) ? pct(p.deposit_fee_pct) : MISSING;
  $("#p-insurance").textContent = p.insurance?.note ?? "";
  $("#p-source").textContent = state.source === "chat" ? "הוזן בשיחה – לא אומת" : "נתוני הדגמה – פרופיל פיקטיבי";
  const errs = p.validation_errors || [];
  $("#p-errors").hidden = !errs.length;
  $("#p-errors").innerHTML = errs.length ? `<span class="ms" aria-hidden="true">warning</span><div><b>חסרים נתונים או שיש בהם בעיה. הניתוח יציין זאת ולא יציג השוואה:</b><ul class="mini-list">${errs.map((e) => `<li>${esc(e)}</li>`).join("")}</ul></div>` : "";
  $("#btn-analyze").innerHTML = '<span class="ms" aria-hidden="true">bolt</span> נתח את המצב הפנסיוני שלי';
  $("#steps").innerHTML = ["בדיקת פרופיל", "טעינת נתוני שוק (פנסיה-נט)", "חישוב בקוד", "ניסוח ממצאים", "אימות פלט", "דירוג לפי סיכון ותועלת"]
    .map((t) => `<li><span class="ms st" aria-hidden="true">radio_button_unchecked</span><div class="grow"><div class="t">${t}</div></div><span class="pill pill-neutral">ממתין</span></li>`).join("");
}

const STEP_ICON = { ok: "check_circle", warning: "warning", failed: "cancel" };
const STEP_PILL = { ok: ["הושלם", "pill-emerald"], warning: ["אזהרה", "pill-amber"], failed: ["נכשל", "pill-danger"] };

async function analyze() {
  const btn = $("#btn-analyze");
  const list = $("#steps");
  const err = $("#analyze-error");
  btn.disabled = true;
  err.hidden = true;
  $("#btn-to-results").hidden = true;
  list.innerHTML = '<li class="running"><span class="ms st" aria-hidden="true">progress_activity</span><div class="grow"><div class="t">מריץ את הניתוח בשרת…</div></div></li>';
  let res;
  try {
    const profile = { ...state.profile };
    delete profile.derived; delete profile.validation_errors;
    res = await getJSON("/api/analyze", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ profile }) });
  } catch (e) {
    list.innerHTML = "";
    err.hidden = false;
    err.innerHTML = `<span class="ms" aria-hidden="true">error</span><div><b>הניתוח לא הושלם.</b> ${esc(e.message)}. לא מוצגות תוצאות.</div>`;
    btn.disabled = false;
    btn.focus();
    return;
  }
  list.innerHTML = "";
  announce("מריץ את הניתוח");
  for (const s of res.steps || []) {
    await sleep(320);
    const [pt, pc] = STEP_PILL[s.status] || ["?", "pill-neutral"];
    list.insertAdjacentHTML("beforeend",
      `<li class="${esc(s.status)}"><span class="ms st" aria-hidden="true">${STEP_ICON[s.status] || "help"}</span><div class="grow"><div class="t">${esc(s.step)}</div><div class="d">${esc(s.detail)}</div></div><span class="pill ${pc}">${pt}</span></li>`);
  }
  btn.disabled = false;
  btn.innerHTML = '<span class="ms" aria-hidden="true">refresh</span> הרץ ניתוח מחדש';
  if (res.status === "failed" || res.status === "invalid_input") {
    err.hidden = false;
    err.innerHTML = `<span class="ms" aria-hidden="true">error</span><div><b>הניתוח לא הושלם.</b> ${esc(res.error)} השלבים למעלה מוצגים כפי שבוצעו בשרת.</div>`;
    btn.focus();
    return;
  }
  state.result = res;
  if (state.chart) { state.chart.destroy(); state.chart = null; }
  renderResults();
  unlock("results");
  unlock("survey");
  $("#btn-to-results").hidden = false;
  $("#btn-to-results").focus({ preventScroll: true });
  announce("הניתוח הושלם. אפשר לעבור לדוח התוצאות.");
}

// ---------------- 3. results: a short summary + detail windows ----------------
// The summary shows only: the verdict, three numbers, and the first step. Everything else
// opens in a window (bottom sheet on phones) so a reader is never shown everything at once.
const term = (key, label) => `<button type="button" class="term" data-term="${key}">${esc(label)}</button>`;

const sheet = { stack: [], current: null };

function destroyChart() { if (state.chart) { state.chart.destroy(); state.chart = null; } }

function paintSheet() {
  const s = sheet.current;
  destroyChart();
  $("#sheet-title").textContent = s.title;
  $("#sheet-body").innerHTML = s.html;
  $("#sheet-back").hidden = !sheet.stack.length;
  $("#sheet-body").scrollTop = 0;
  if (s.onOpen) requestAnimationFrame(() => s.onOpen());
  if ($("#sheet").open) focusEl($("#sheet-title")); // content was swapped inside an open window
}

function openSheet(title, html, onOpen) {
  const dlg = $("#sheet");
  if (dlg.open && sheet.current) sheet.stack.push(sheet.current);
  sheet.current = { title, html, onOpen };
  paintSheet();
  if (!dlg.open) dlg.showModal();
}

function bindSheet() {
  const dlg = $("#sheet");
  $("#sheet-close").addEventListener("click", () => dlg.close());
  $("#sheet-back").addEventListener("click", () => {
    if (!sheet.stack.length) return; // nothing to go back to
    sheet.current = sheet.stack.pop();
    paintSheet();
  });
  dlg.addEventListener("click", (e) => { if (e.target === dlg) dlg.close(); }); // click on the dimmed backdrop
  dlg.addEventListener("close", () => { destroyChart(); sheet.stack = []; sheet.current = null; });
  document.addEventListener("click", (e) => {
    const t = e.target.closest("[data-term]");
    if (t) { openTerm(t.dataset.term); return; }
    const b = e.target.closest("[data-sheet]");
    if (b && SHEETS[b.dataset.sheet]) SHEETS[b.dataset.sheet]();
  });
}

function openTerm(key) {
  const g = GLOSSARY[key];
  if (!g) return;
  openSheet(g.title, `<p>${esc(g.body)}</p>${g.example ? `<div class="note"><span class="ms" aria-hidden="true">lightbulb</span><div>${esc(g.example)}</div></div>` : ""}`);
}

const range = (a, cls = "r") => {
  const v = a.filter((x) => x != null).sort((x, y) => x - y);
  if (!v.length) return "";
  return v.length === 2 && Math.round(v[0]) !== Math.round(v[1])
    ? `<span class="${cls}">${ils(v[0])}</span> <span class="to">עד</span> <span class="${cls}">${ils(v[1])}</span>`
    : `<span class="${cls}">${ils(v[v.length - 1])}</span>`;
};

function verdictHTML(res) {
  const m = res.market || {}, ctx = m.context || {}, c = res.calcs || {}, p = state.profile;
  const ids = (res.findings || []).map((f) => f.finding_id);
  if (res.status === "insufficient") {
    return `<div class="verdict"><span class="pill pill-danger">אין מספיק מידע להשוואה</span>
      <h2>לא ניתן להשוות את דמי הניהול שלך לשוק</h2><p>${esc((m.messages || []).join(" "))}</p>
      <p>בלי נתוני שוק עדכניים ואמינים, המערכת לא מציגה סכומים או המלצות.</p></div>`;
  }
  const n = ctx.funds_compared, k = ctx.funds_cheaper_than_you;
  const noGap = ids.includes("F-no-gap") || ctx.verdict === "lower";
  const avg = term("market_average", "ממוצע שנגבה בפועל");
  let h, body, cls = "";
  if (noGap) { cls = "good"; h = "לא נמצא פער משמעותי בדמי הניהול"; body = `דמי הניהול שלך קרובים ל${avg} בקרנות שבדקנו.`; }
  else if (ctx.verdict === "higher_than_all") { h = "דמי הניהול שלך גבוהים מהממוצע בכל הקרנות שבדקנו"; body = `אילו היית משלם את ה${avg} בכל אחת מ-${n} הקרנות המקיפות שבדקנו, היית משלם פחות.`; }
  else if (ctx.verdict === "higher_than_most") { h = "דמי הניהול שלך גבוהים מהממוצע ברוב הקרנות שבדקנו"; body = `${k} מתוך ${n} קרנות מקיפות גובות בממוצע פחות ממה שאתה משלם (${avg}).`; }
  else { h = "דמי הניהול שלך באמצע השוק"; body = `רק ${k} מתוך ${n} קרנות מקיפות גובות בממוצע פחות ממה שאתה משלם (${avg}).`; }
  const first = (res.findings || []).find((f) => f.finding_id !== "F-insufficient");
  const cert = first ? CERT[first.certainty] : CERT[2];
  const kpis = [];
  if (c.cur_y1_total_fees) {
    kpis.push(`<div class="kpi neutral"><div class="k">כמה דמי ניהול אתה משלם בשנה הקרובה, בערך</div><div class="v"><span class="r">${ils(c.cur_y1_total_fees.value)}</span></div>
      <div class="why">${ils(c.cur_y1_dep_fees.value)} מההפקדות החודשיות ו-${ils(c.cur_y1_acc_fees.value)} מהחיסכון שנצבר</div></div>`);
  }
  if (!noGap && c.median_y1) {
    kpis.push(`<div class="kpi"><div class="k">כמה אפשר אולי לחסוך כבר בשנה הראשונה</div><div class="v">${range([c.median_y1?.value, c.alt1_y1?.value])}</div>
      <div class="why">אם התנאים שלך היו כמו בקרן שבאמצע השוק, ועד הקרן הזולה ביותר עבורך</div></div>`);
    kpis.push(`<div class="kpi"><div class="k">ומה זה אומר עד גיל ${p.planned_retirement_age}?</div><div class="v">${range([c.median_gap_central?.value, c.alt1_gap_central?.value])}</div>
      <div class="why">תוספת אפשרית לחיסכון ביום הפרישה (תרחיש מרכזי, בערכים של היום)</div></div>`);
  }
  return `<div class="verdict ${cls}">
    <div class="row gap"><span class="pill ${cert[1]}">${cert[0]}</span>${term("certainty", "מה זה אומר?")}</div>
    <h2>${h}</h2><p>${body}</p>
    ${kpis.length ? `<div class="kpis">${kpis.join("")}</div>` : ""}
    <p style="font-size:12.5px">אלה הערכות לפי הנחות, לא הבטחה ולא הצעה מהקרן. ${term("real_return", "מהן ההנחות?")}</p></div>`;
}

function nextStepHTML(res) {
  const first = (res.findings || []).find((f) => f.finding_id !== "F-insufficient" && f.risk === "low");
  if (!first) return "";
  const noGap = first.finding_id === "F-no-gap";
  return `<div class="card next-step">
    <div class="card-head"><span class="icon-bubble emerald ms" aria-hidden="true">flag</span><h2 class="grow">${noGap ? "מה כדאי לעשות" : "הצעד הראשון שכדאי לעשות"}</h2></div>
    <p><b>${esc(first.title)}</b></p><p>${esc(first.next_step)}</p>
    <div class="row gap"><span class="pill ${RISK.low[1]}">${RISK.low[0]}</span>${term("risk_level", "מה זה סיכון נמוך?")}</div>
    <button type="button" class="btn btn-ghost btn-block" data-sheet="steps">לכל הצעדים לפי סדר <span class="ms" aria-hidden="true">arrow_back</span></button></div>`;
}

function tilesHTML(res) {
  const t = (k, icon, title, desc) => `<button type="button" class="tilebtn" data-sheet="${k}"><span class="icon-bubble ms" aria-hidden="true">${icon}</span><span><div class="t">${title}</div><div class="d">${desc}</div></span><span class="ms chev" aria-hidden="true">chevron_left</span></button>`;
  const full = res.status !== "insufficient";
  return `<div class="section-head"><h2>רוצה להבין יותר?</h2></div><div class="tilegrid">
    ${full ? t("paying", "payments", "כמה אני משלם בשנה?", "הסבר פשוט עם דוגמאות") : ""}
    ${full ? t("market", "compare_arrows", "איך אני מול השוק?", "הקרנות שבדקנו") : ""}
    ${res.scenarios ? t("future", "query_stats", "מה זה אומר עד הפרישה?", "שלושה תרחישים וגרף") : ""}
    ${full ? t("steps", "checklist_rtl", "כל הצעדים לפי סדר", "מה קודם, ומה לבחון בזהירות") : ""}
    ${full ? t("facts", "fact_check", "הנתונים מאחורי הממצאים", "חישובים, הנחות ומגבלות") : ""}
    ${t("sources", "policy", "מאיפה המידע?", "מקורות, ומה לא נבדק")}
    ${t("glossary", "menu_book", "מילון מונחים", "הסברים במילים פשוטות")}</div>`;
}

function renderResults() {
  const res = state.result, m = res.market || {};
  const parts = [];
  if (res.generated_by === "template") {
    parts.push(`<div class="alert alert-info"><span class="ms" aria-hidden="true">info</span><div>הניסוח בדוח נוצר <b>מתבנית קבועה, לא על ידי מודל AI</b>. החישובים והדירוג נעשו בקוד.</div></div>`);
  }
  if (m.last_refresh_failed) parts.push(`<div class="alert alert-warn"><span class="ms" aria-hidden="true">warning</span><div>${esc((m.messages || []).join(" "))}</div></div>`);
  parts.push(verdictHTML(res), nextStepHTML(res), tilesHTML(res));
  parts.push(`<button class="btn btn-primary btn-block" data-goto="survey">מעבר לשאלון המשוב <span class="ms" aria-hidden="true">arrow_back</span></button>
    <p class="fine" style="text-align:center">אבטיפוס לימודי. ההמלצות מבוססות על נתוני הדגמה ועל נתוני שוק ציבוריים, ואינן ייעוץ פנסיוני אישי.</p>`);
  $("#results-empty").hidden = true;
  $("#results").innerHTML = parts.join("");
  bindDynamic($("#results"));
}

// ---- detail windows ----
const SHEETS = {
  paying() {
    const c = state.result.calcs || {}, p = state.profile;
    if (!c.cur_y1_total_fees) { openSheet("כמה אני משלם בשנה?", `<p>אין מספיק נתונים כדי לחשב.</p>`); return; }
    openSheet("כמה אני משלם בשנה?", `
      <p>קרן הפנסיה גובה ממך כסף על ניהול החיסכון שלך. יש שני סוגים של דמי ניהול, והם נגבים במקביל:</p>
      <div class="tile tile-col"><div class="label">${term("deposit_fee", "דמי ניהול מהפקדות")} · אצלך ${pct(p.deposit_fee_pct)}</div>
        <div>על כל 1,000 ₪ שמופקדים לפנסיה, <b>${ils(c.cur_dep_per_1000.value)}</b> הולכים לקרן.</div></div>
      <div class="tile tile-col"><div class="label">${term("accumulation_fee", "דמי ניהול מצבירה")} · אצלך ${pct(p.accumulation_fee_pct)} בשנה</div>
        <div>על כל 100,000 ₪ שכבר נצברו בחשבון, <b>${ils(c.cur_acc_per_100k.value)}</b> בשנה הולכים לקרן.</div></div>
      <div class="big-example"><div class="label">בשנה הקרובה, בערך <span class="pill pill-neutral xs">הערכה</span></div>
        <div class="line"><span>מההפקדות החודשיות</span>${N(ils(c.cur_y1_dep_fees.value))}</div>
        <div class="line"><span>מהחיסכון שנצבר</span>${N(ils(c.cur_y1_acc_fees.value))}</div>
        <div class="line"><span>סך הכול</span>${N(ils(c.cur_y1_total_fees.value))}</div></div>
      <p class="fine">הערכה לפי ההנחות: הפקדה של ${(state.profile.derived?.contribution_rate * 100).toFixed(1)}% מהשכר ותשואה מרכזית. הסכום בפועל ישתנה עם השכר והתשואות.</p>
      <div class="note"><span class="ms" aria-hidden="true">lightbulb</span><div>האחוזים נראים קטנים, אבל הם נגבים כל חודש ובכל שנה במשך עשרות שנים, ולכן ההפרש בין קרן יקרה לזולה מצטבר לסכום גדול.</div></div>`);
  },

  market() {
    const res = state.result, c = res.calcs || {}, m = res.market || {}, p = state.profile;
    if (!c.alt1_dep) { openSheet("איך אני מול השוק?", `<p>אין נתוני שוק להשוואה.</p>`); return; }
    const fund = (res.findings.find((f) => f.finding_id === "F-switch-1")?.title || "").replace(/^לבחון מעבר ל/, "");
    const delta = (cur, alt) => `${Math.round(((alt - cur) / cur) * 100)}%`;
    openSheet("איך אני מול השוק?", `
      <p>השוואנו את דמי הניהול שלך ל${term("market_average", "ממוצע שנגבה בפועל")} ב-${m.context?.funds_compared ?? "—"} ${term("comprehensive_fund", "קרנות פנסיה מקיפות")}.</p>
      <div class="matrix">
        <div class="mcol"><div class="h">מה שאתה משלם <span class="dot"></span></div>
          <div class="mval"><div class="l">מצבירה</div><div class="v">${N(pct(p.accumulation_fee_pct))}</div></div>
          <div class="mval"><div class="l">מהפקדה</div><div class="v">${N(pct(p.deposit_fee_pct))}</div></div>
          <div class="foot">${state.source === "chat" ? "נתון שהזנת" : "נתון פרופיל (הדגמה)"}</div></div>
        <div class="mcol alt"><div class="h">הקרן הזולה ביותר עבורך <span class="dot"></span></div>
          <div class="mval"><div class="l">מצבירה</div><div class="v">${N(pct(c.alt1_acc.value))}<span class="delta">${delta(p.accumulation_fee_pct, c.alt1_acc.value)}</span></div></div>
          <div class="mval"><div class="l">מהפקדה</div><div class="v">${N(pct(c.alt1_dep.value))}<span class="delta">${delta(p.deposit_fee_pct, c.alt1_dep.value)}</span></div></div>
          <div class="foot">${esc(fund)}</div></div>
      </div>
      <div class="meta-box"><div class="line"><span class="ms" aria-hidden="true">info</span><div>אלה ממוצעים שנגבו מכלל העמיתים בקרן, <b>לא הצעה אישית</b>. לא ידוע אם התנאים האלה זמינים לך. כדי לדעת, צריך לבקש הצעה מהקרן.</div></div>
        <div class="line"><span class="ms" aria-hidden="true">verified</span><div>מקור: ${term("pensia_net", "פנסיה-נט")} · תקופת דיווח ${period(m.report_period)} · נאסף ${dateHe(m.collected_at)}</div></div></div>
      ${allFundsBars(m, p)}`);
  },

  future() {
    const s = state.result.scenarios, p = state.profile;
    if (!s) { openSheet("מה זה אומר עד הפרישה?", `<p>אין מספיק נתונים לתחזית.</p>`); return; }
    openSheet(`מה זה אומר עד גיל ${p.planned_retirement_age}?`, `
      <p>כך יכול להיראות החיסכון ביום הפרישה, אם תמשיך לשלם את דמי הניהול הנוכחיים, לעומת דמי ניהול בגובה הממוצע ב<b>${esc(s.compared_fund)}</b>. אף אחד לא יודע מה יהיו התשואות, ולכן יש שלושה תרחישים (${term("scenario", "מה זה תרחיש?")}).</p>
      <div class="seg" role="group" aria-label="בחירת תרחיש">${s.items.map((i) => `<button type="button" aria-pressed="${i.scenario === "central"}" data-sc="${esc(i.scenario)}" class="${i.scenario === "central" ? "on" : ""}"><b>${esc(i.label)}</b>${(i.annual_real_return * 100).toFixed(1)}%</button>`).join("")}</div>
      <div class="scen-panel" id="scen-panel"></div>
      <div class="note"><span class="ms" aria-hidden="true">lock_clock</span><div>הסכומים בכוח הקנייה של היום (${term("real_return", "תשואה ריאלית")}). התשואות הן <b>הנחות</b> להמחשה, לא תחזית ולא הבטחה. קצבה חודשית תחושב בשלב הבא.</div></div>`,
      () => {
        renderScenario("central");
        document.querySelectorAll("#sheet-body .seg button").forEach((b) => b.addEventListener("click", () => {
          document.querySelectorAll("#sheet-body .seg button").forEach((x) => { x.classList.toggle("on", x === b); x.setAttribute("aria-pressed", String(x === b)); });
          renderScenario(b.dataset.sc);
          const it = s.items.find((i) => i.scenario === b.dataset.sc);
          announce(`תרחיש ${it.label}: צבירה עם התנאים שלך ${ils(it.current_final)}, תוספת אפשרית ${ils(it.gap)}`);
        }));
      });
  },

  steps() {
    const plan = (state.result.findings || []).filter((f) => f.finding_id !== "F-insufficient");
    let n = 0;
    const item = (f) => `<div class="plan-item ${esc(f.risk)}"><div class="top"><span class="n">${++n}</span><div class="grow"><h3>${esc(f.title)}</h3>
      <div class="row gap" style="margin-top:6px"><span class="pill ${RISK[f.risk][1]}">${RISK[f.risk][0]}</span><span class="pill ${CERT[f.certainty][1]}">${CERT[f.certainty][0]}</span></div>
      ${f.ranking_value_ils != null ? `<div class="val">פער משוער בפרישה (תרחיש מרכזי): כ-${N(ils(f.ranking_value_ils))}</div>` : `<div class="val">ללא הערכה כספית</div>`}
      <div class="why">${esc(f.next_step)}</div></div></div></div>`;
    const low = plan.filter((f) => f.risk === "low"), high = plan.filter((f) => f.risk === "high");
    openSheet("כל הצעדים לפי סדר", `
      <p>הצעדים מסודרים לפי ${term("risk_level", "רמת הסיכון")} של הפעולה: קודם מה שלא מסכן כלום, ורק אחר כך מה שדורש זהירות. בתוך כל קבוצה, הסדר הוא לפי הסכום האפשרי.</p>
      ${low.length ? `<div class="plan-group-title"><span class="ms sm" aria-hidden="true">shield</span> קודם: פעולות בסיכון נמוך</div>${low.map(item).join("")}` : ""}
      ${high.length ? `<div class="plan-group-title"><span class="ms sm" aria-hidden="true">warning</span> אחר כך: לבחון בזהירות</div>${high.map(item).join("")}` : ""}`);
  },

  facts() {
    const res = state.result;
    openSheet("הנתונים מאחורי הממצאים", `<p>כאן אפשר לבדוק מאיפה בא כל מספר: מה הוא עובדה, מה הערכה, ואיך חושב.</p>
      <div class="legend"><span class="f">עובדה: נתון מפרופיל או ממקור</span><span class="e">הערכה: חישוב לפי הנחות</span><span class="a">ניסוח: טקסט אוטומטי</span></div>
      ${(res.findings || []).map((f) => findingCard(f, res.calcs || {})).join("")}`);
  },

  sources() {
    openSheet("מאיפה המידע?", sourcesInner(), loadAssumptions);
  },

  glossary() {
    openSheet("מילון מונחים", `<dl class="gloss">${Object.entries(GLOSSARY).map(([, g]) => `<dt>${esc(g.title)}</dt><dd>${esc(g.body)}</dd>`).join("")}</dl>`);
  },
};

function allFundsBars(m, p) {
  const funds = (m.funds || []).filter((f) => f.comparable);
  if (!funds.length) return "";
  const block = (title, key, mine) => {
    const rows = funds.map((f) => ({ name: f.parent_company, v: f[key] })).concat([{ name: "אתה", v: mine, me: true }]).sort((a, b) => b.v - a.v);
    const max = Math.max(...rows.map((r) => r.v)) || 1;
    return `<div class="label mt">${title}</div><div class="bars">${rows.map((r) => `<div class="bar-row${r.me ? " me" : ""}"><span class="bar-name" title="${esc(r.name)}">${esc(r.name)}</span><span class="bar-track"><span class="bar-fill" style="width:${(r.v / max) * 100}%"></span></span><span class="bar-val">${pct(r.v)}</span></div>`).join("")}</div>`;
  };
  return `<h3>כל ${funds.length} הקרנות</h3>${block("דמי ניהול מהפקדה (ממוצע בפועל)", "deposit_fee_pct", p.deposit_fee_pct)}${block("דמי ניהול מצבירה (ממוצע בפועל)", "accumulation_fee_pct", p.accumulation_fee_pct)}`;
}

function renderScenario(name) {
  const it = state.result.scenarios.items.find((i) => i.scenario === name);
  $("#scen-panel").innerHTML = `
    <div class="row between"><h3>תרחיש ${esc(it.label)}</h3><span class="pill pill-neutral">תשואה ריאלית ${(it.annual_real_return * 100).toFixed(1)}% (הנחה)</span></div>
    <div class="scen-kpis">
      <div><div class="k">הצבירה בפרישה עם התנאים שלך היום</div>${N(ils(it.current_final))}</div>
      <div class="gain"><div class="k">תוספת אפשרית אם דמי הניהול היו כמו הממוצע</div>כ-${N(ils(it.gap))}</div>
    </div>
    <div class="chart-box"><canvas id="chart" role="img" aria-label="גרף צבירה לפי גיל. הנתונים המלאים נמצאים בטבלה שאחרי הגרף."></canvas></div>
    ${chartTable(it, state.result.scenarios)}`;
  drawChart(name);
}

// Text alternative for the chart: the same numbers the chart draws.
function chartTable(it, s) {
  const rows = it.current_yearly.map((v, k) => `<tr><th scope="row">${s.start_age + k + 1}</th><td class="n">${ils(v)}</td><td class="n">${ils(it.alternative_yearly[k])}</td></tr>`).join("");
  return `<details class="chart-data"><summary>הנתונים של הגרף בטבלה</summary><div class="table-wrap"><table>
    <caption class="sr-only">צבירה משוערת לפי גיל, תרחיש ${esc(it.label)}</caption>
    <thead><tr><th scope="col">גיל</th><th scope="col">התנאים שלך היום</th><th scope="col">ממוצע ${esc(s.compared_fund)}</th></tr></thead><tbody>${rows}</tbody></table></div></details>`;
}

function drawChart(name) {
  const s = state.result?.scenarios;
  const cv = $("#chart");
  if (!s || !cv) return;
  if (!window.Chart) { cv.parentElement.innerHTML = '<p class="sub">הגרף לא נטען. הנתונים מופיעים בכרטיסים.</p>'; return; }
  const it = s.items.find((i) => i.scenario === name);
  destroyChart();
  const css = getComputedStyle(document.documentElement);
  Chart.defaults.color = css.getPropertyValue("--muted").trim() || "#64748b";
  Chart.defaults.borderColor = css.getPropertyValue("--line").trim() || "#e2e8f0";
  state.chart = new Chart(cv, {
    type: "line",
    data: { labels: it.current_yearly.map((_, k) => s.start_age + k + 1), datasets: [
      { label: "התנאים שלך היום", data: it.current_yearly, borderColor: "#64748b", backgroundColor: "#64748b", pointRadius: 0, borderWidth: 2, borderDash: [6, 4] },
      { label: `ממוצע ${s.compared_fund}`, data: it.alternative_yearly, borderColor: "#059669", backgroundColor: "rgba(5,150,105,.08)", fill: "-1", pointRadius: 0, borderWidth: 2.5 },
    ] },
    options: {
      maintainAspectRatio: false, interaction: { mode: "index", intersect: false },
      ...(reducedMotion() ? { animation: false } : {}),
      plugins: { legend: { rtl: true, labels: { boxWidth: 12, font: { family: "Rubik" } } },
        tooltip: { rtl: true, callbacks: { title: (t) => `גיל ${t[0].label}`, label: (ctx) => `${ctx.dataset.label}: ${ils(ctx.parsed.y)}` } } },
      scales: { x: { grid: { display: false }, ticks: { font: { family: "Rubik" }, maxTicksLimit: 8 } },
        y: { ticks: { font: { family: "Rubik" }, callback: (v) => `${(v / 1e6).toFixed(1)} מ׳` } } },
    },
  });
}

function findingCard(f, calcs) {
  const refs = f.calc_refs.map((id) => calcs[id]).filter(Boolean);
  const kv = (arr) => `<div class="kv">${arr.map((x) => `<div><div class="l">${esc(x.label)}</div>${N(fmtCalc(x))}<div class="f">${esc(x.formula)}</div></div>`).join("")}</div>`;
  const facts = refs.filter((x) => x.kind === "fact"), ests = refs.filter((x) => x.kind === "estimate");
  const src = f.source_refs.length
    ? f.source_refs.map((s) => (s === "pensianet_2024_now" ? '<li><a href="https://data.gov.il/dataset/pensia-net" target="_blank" rel="noopener">פנסיה-נט – רשות שוק ההון (data.gov.il)</a></li>' : `<li>${esc(s)}</li>`)).join("")
    : "<li>הנתונים שבפרופיל בלבד</li>";
  return `<div class="finding"><h3>${esc(f.title)}</h3>
    <div class="tags"><span class="pill ${CERT[f.certainty][1]}">${CERT[f.certainty][0]}</span><span class="pill ${RISK[f.risk][1]}">${RISK[f.risk][0]}</span><span class="pill pill-sky">${f.generated_by === "template" ? "ניסוח: תבנית, לא AI" : "ניסוח: מודל AI"}</span></div>
    ${facts.length ? `<div class="blk fact"><div class="lbl">עובדות</div>${kv(facts)}</div>` : ""}
    ${ests.length ? `<div class="blk est"><div class="lbl">הערכות (חישוב לפי הנחות)</div>${kv(ests)}</div>` : ""}
    <div class="blk ai"><div class="lbl">ממצא והסבר</div><p>${esc(f.finding)}</p><p>${esc(f.explanation)}</p></div>
    <p><b>הצעד הבא:</b> ${esc(f.next_step)}</p>
    ${f.assumptions.length ? `<div class="label mt">הנחות</div><ul class="mini-list">${f.assumptions.map((a) => `<li>${esc(a)}</li>`).join("")}</ul>` : ""}
    ${f.limitations.length ? `<div class="label mt">מגבלות</div><ul class="mini-list">${f.limitations.map((a) => `<li>${esc(a)}</li>`).join("")}</ul>` : ""}
    <div class="label mt">מקורות</div><ul class="mini-list">${src}</ul></div>`;
}

const VSTATUS = { verified: ["אומת", "pill-emerald"], partial: ["אומת חלקית", "pill-amber"], not_checked: ["לא נבדק", "pill-amber"], failed: ["נכשל", "pill-danger"] };

function sourcesInner() {
  const man = state.sources?.manifest || {};
  const snap = state.sources?.snapshot;
  const last = man.last_attempt;
  const cov = snap?.coverage;
  const rejected = snap?.rejected || [];
  const srcs = (man.sources || []).map((s) => {
    const [t, cls] = VSTATUS[s.verification_status] || [s.verification_status, "pill-neutral"];
    return `<div class="tile tile-col"><div class="row between"><a href="${esc(s.url)}" target="_blank" rel="noopener"><b>${esc(s.name)}</b></a><span class="pill ${cls}">${esc(t)}</span></div>
      <div class="sub">${esc(s.publisher)} · ${esc(s.data_type)}</div>
      ${s.collected_at ? `<div class="sub">נאסף: ${dateHe(s.collected_at)} · עודכן במקור: ${dateHe(s.published_or_updated)}</div>` : ""}
      ${s.coverage ? `<div class="sub">כיסוי: ${esc(s.coverage)}</div>` : ""}
      ${(s.known_limitations || []).length ? `<ul class="mini-list">${s.known_limitations.map((l) => `<li>${esc(l)}</li>`).join("")}</ul>` : ""}</div>`;
  }).join("");
  return `
    <div class="meta-box"><div class="line"><span class="ms" aria-hidden="true">database</span><div><b>מצב מאגר נתוני השוק:</b> רענון אחרון ${dateHe(last?.at)}: ${last?.status === "success" ? "הצליח" : `<b style="color:var(--danger)">נכשל</b> (${esc(last?.error)})`}.
      ${cov ? ` נכללו ${cov.funds_comparable} קרנות מקיפות ו-${cov.tracks_included} מסלולים, תקופה ${period(snap.latest_report_period)}. ${esc(cov.note)}` : ""}</div></div>
      ${rejected.length ? `<div class="line"><span class="ms" aria-hidden="true">filter_alt_off</span><div>${rejected.length} מסלולים לא נכללו (לא דווחו בתקופה האחרונה או חסרים בהם נתונים).</div></div>` : ""}</div>
    ${srcs}
    <h3>הנחות החישוב</h3><div id="assumptions-table" class="table-wrap"><p class="sub">טוען…</p></div>
    <h3>מה לא נבדק בגרסה זו</h3>
    <ul class="mini-list"><li>כיסוי ביטוחי (נכות ושארים), והשלכות של מעבר קרן עליו.</li><li>חישוב קצבה חודשית.</li><li>תשואות, שירות ואיתנות של הקרנות.</li><li>הצעות אישיות של קרנות וזכאות לתנאים מסוימים.</li></ul>`;
}

async function loadAssumptions() {
  const el = $("#assumptions-table");
  if (!el) return;
  try {
    const a = await getJSON("/api/assumptions");
    const rows = Object.entries(a).filter(([k, v]) => v && typeof v === "object" && "status" in v && k !== "_meta").map(([k, v]) => {
      const val = k === "scenarios" ? ["conservative", "central", "optimistic"].map((n) => `${v[n].label} ${(v[n].annual_real_return * 100).toFixed(1)}%`).join(" · ")
        : k === "legal_fee_caps_pct" ? `הפקדה ${v.deposit}% · צבירה ${v.accumulation}%`
        : k === "market_data_max_age_months" ? `${v.value} חודשים`
        : k === "materiality_threshold_first_year_ils" ? ils(v.value)
        : `${(v.value * 100).toFixed(1)}%`;
      const st = v.status === "pending_approval" ? '<span class="pill pill-amber xs">ממתין לאישור</span>' : v.status === "needs_official_source" ? '<span class="pill pill-amber xs">דורש מקור רשמי</span>' : esc(v.status);
      return `<tr><td>${esc(v.note)}</td><td class="n">${esc(val)}</td><td>${st}</td></tr>`;
    }).join("");
    el.innerHTML = `<table><thead><tr><th>הנחה</th><th>ערך</th><th>סטטוס</th></tr></thead><tbody>${rows}</tbody></table>`;
  } catch {
    el.innerHTML = '<p class="sub">לא ניתן לטעון את ההנחות.</p>';
  }
}

// ---------------- 4. survey ----------------
function renderSurvey() {
  const demo = state.source === "demo";
  const SURVEY_DEMO = demo ? SURVEY_DEFAULTS : { q1: null, q2: null, q3: null, q3a: [], q4: null, q5: "" };
  const intro = document.querySelector("#screen-survey .card-soft p.sub");
  if (intro) intro.innerHTML = demo
    ? "בגרסה החיה המשתמשים ימלאו את השאלון אחרי קבלת הדוח. בדמו הזה התשובות הן תשובות לדוגמה של עידו, המשתמש הפיקטיבי. הן <b>אינן</b> תוצאות מדידה אמיתיות, ושום תשובה לא נשמרת."
    : "בגרסה החיה המשתמשים ימלאו את השאלון אחרי קבלת הדוח. זוהי הדמיה: התשובות <b>אינן נשמרות</b> ואינן נספרות כמדידה.";
  const radio = (name, opts) => opts.map(([v, l]) => `<label class="opt"><input type="radio" name="${name}" value="${v}" ${SURVEY_DEMO[name] === v ? "checked" : ""}> ${l}</label>`).join("");
  const scale = (name, lo, hi) => `<div class="scale">${[1, 2, 3, 4, 5].map((n) => `<label><input type="radio" name="${name}" value="${n}" ${SURVEY_DEMO[name] === String(n) ? "checked" : ""} aria-label="${n}${n === 1 ? ` – ${lo}` : n === 5 ? ` – ${hi}` : ""}"><span aria-hidden="true">${n}</span></label>`).join("")}</div><div class="scale-legend"><span>1 = ${lo}</span><span>5 = ${hi}</span></div>`;
  const checks = [["fund", "לפנות לקרן בנוגע לדמי ניהול"], ["insurance", "לבדוק את הכיסוי הביטוחי"], ["advisor", "להתייעץ עם יועץ פנסיוני מורשה"], ["other_funds", "לבחון קרנות או מסלולים אחרים"], ["other", "אחר"]]
    .map(([v, l]) => `<label class="opt"><input type="checkbox" name="q3a" value="${v}" ${SURVEY_DEMO.q3a.includes(v) ? "checked" : ""}> ${l}</label>`).join("");
  // Each question is a named group, so a screen reader says the question with every option.
  const q = (n, title, body) => `<div class="card" role="group" aria-labelledby="q${n}-title"><div class="q-head"><span class="q-num" aria-hidden="true">${n}</span><h2 class="q-title" id="q${n}-title">${title}</h2></div>${body}</div>`;
  $("#survey-form").innerHTML =
    q(1, "האם זיהית בדוח לפחות הזדמנות אחת לשיפור במצב הפנסיוני שלך?", radio("q1", [["new", "כן, וזה היה חדש לי"], ["known", "כן, אבל כבר ידעתי על זה"], ["none", "לא זיהיתי הזדמנות"]])) +
    q(2, "עד כמה ברורים לך הממצאים וההשלכות הכלכליות שלהם?", scale("q2", "לא ברורים בכלל", "ברורים מאוד")) +
    q(3, "האם אתה מתכוון לפעול בעקבות אחד הממצאים בחודש הקרוב?", radio("q3", [["yes", "כן, בהחלט"], ["likely", "כנראה"], ["unsure", "לא בטוח"], ["no", "לא"]]) +
      `<div id="q3a-wrap" role="group" aria-labelledby="q3a-title"><div class="label mt" id="q3a-title">איזו פעולה? (אפשר לסמן כמה)</div>${checks}</div>`) +
    q(4, "עד כמה אתה סומך על הממצאים שהוצגו?", scale("q4", "כלל לא", "מאוד")) +
    q(5, "מה היה חסר או לא ברור?", `<textarea name="q5" aria-labelledby="q5-title">${esc(SURVEY_DEMO.q5)}</textarea>`) +
    `<button class="btn btn-primary btn-block" type="submit"><span class="ms" aria-hidden="true">task_alt</span> סיום (הדמיה – לא נשמר)</button><p class="fine" id="survey-msg" role="status" style="text-align:center"></p>`;
  const form = $("#survey-form");
  const toggle = () => { const v = form.q3.value; $("#q3a-wrap").hidden = !(v === "yes" || v === "likely"); };
  form.addEventListener("change", toggle);
  toggle();
  form.addEventListener("submit", (e) => { e.preventDefault(); $("#survey-msg").textContent = "התשובות לא נשלחו ולא נשמרו. זוהי הדמיה של השאלון בגרסה החיה."; });
}

// ---------------- wiring ----------------
function bindDynamic(root) {
  root.querySelectorAll("[data-goto]").forEach((b) => b.addEventListener("click", () => go(b.dataset.goto)));
  root.querySelectorAll("details.disclosure").forEach((d) => d.addEventListener("toggle", () => { if (d.open) loadAssumptions(); }, { once: true }));
}

document.addEventListener("DOMContentLoaded", () => {
  bindDynamic(document);
  applyTheme(currentTheme(), { persist: false });
  $("#theme-toggle").addEventListener("click", () => applyTheme(currentTheme() === "dark" ? "light" : "dark"));
  bindChat();
  bindSheet();
  $("#btn-connect").addEventListener("click", connect);
  $("#how-toggle").addEventListener("click", (e) => {
    const open = $("#how-body").hidden;
    $("#how-body").hidden = !open;
    e.currentTarget.setAttribute("aria-expanded", String(open));
  });
  $("#btn-analyze").addEventListener("click", analyze);
  initAvatar();
  bindAuth();
  $("#btn-a11y-statement").addEventListener("click", openStatement);
  $("#skip-link").addEventListener("click", (e) => { e.preventDefault(); $("#main").focus(); });
  // Nothing of the app is shown or loaded until the server confirms who is signed in.
  fetch("/api/auth/me").then((r) => r.json()).then((me) => (me.username ? enterSite(me.username) : showAuth("register")))
    .catch(() => showAuth("login", "לא ניתן להתחבר לשרת. אפשר לרענן את העמוד."));
});

// Runs once, after sign-in.
function startApp() {
  loadAvatar();
  getJSON("/api/sources").then((s) => { state.sources = state.sources || s; }).catch(() => {});
  const saved = load();
  if (saved?.chat?.state) {
    state.chat = saved.chat;
    state.chat.log = state.chat.log.filter((m) => !m.typing);
    $("#chat-text").disabled = state.chat.state.phase === "done";
    renderChat();
  } else {
    chatSend(null);
  }
  if (saved?.profile) applyProfile(saved.profile, saved.source, { silent: true });
  else renderSurvey();
}
