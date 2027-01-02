"use strict";
/* The fee slider: drag from today's fees to the cheapest fund's fees and watch the savings at retirement change.
   The server calculates every position in advance (tools.fee_slider, POST /api/fee-slider). This file only
   picks a position and animates the drawing between them: it never calculates an amount.
   The drawing is the gap itself (what the slider position adds to the savings, year by year), so the
   difference is big enough to see; the balances themselves are in the table. */

const SLIDER_TWEEN_MS = 380, SLIDER_SWEEP_MS = 2400;

function sliderHTML(d, fund) {
  const top = d.points.at(-1);
  return `<div class="fslider">
    <p class="fs-lead">בגיל ${d.retirement_age} יהיו לך בערך</p>
    <p class="fs-big" id="fs-big"></p>
    <p class="fs-sub" id="fs-sub"></p>
    <p class="fs-cap">כך גדל ההפרש בחיסכון, שנה אחרי שנה</p>
    <svg class="fs-chart" viewBox="0 0 600 250" role="img" aria-label="גרף: ההפרש בחיסכון בין התנאים שלך היום לדמי הניהול שבמחוון, לפי גיל. ככל שמזיזים את המחוון לדמי ניהול נמוכים יותר, ההפרש גדל. הנתונים מופיעים גם בטבלה מתחת למחוון." focusable="false">
      <g id="fs-grid"></g><path id="fs-area" class="fs-area"/><path id="fs-alt" class="fs-alt"/><circle id="fs-dot" class="fs-dot" r="6"/>
    </svg>
    <div class="fs-range">
      <label for="fs-range">מזיזים כדי לראות את ההפרש</label>
      <input type="range" id="fs-range" min="0" max="${d.points.length - 1}" step="1" value="0" aria-describedby="fs-fees">
      <div class="fs-ends"><span>התנאים שלך היום</span><span>כמו הממוצע ב${esc(fund)}</span></div>
      <p class="fs-fees" id="fs-fees"></p>
    </div>
    <div class="chips"><button type="button" class="chip" data-at="0">התנאים שלי היום</button><button type="button" class="chip" data-at="${d.points.length - 1}">כמו הממוצע ב${esc(fund)}</button></div>
    <details class="chart-data"><summary>הנתונים של הגרף כטבלה</summary><div class="table-wrap" tabindex="0" role="region" aria-label="טבלת הגרף"><table>
      <caption class="sr-only">צבירה לפי גיל, התנאים שלך היום מול דמי הניהול שבמחוון, וההפרש ביניהם</caption>
      <thead><tr><th scope="col">גיל</th><th scope="col">התנאים שלך היום</th><th scope="col">דמי הניהול במחוון</th><th scope="col">ההפרש</th></tr></thead><tbody id="fs-rows"></tbody></table></div></details>
    <p class="fine">הערכה לפי התרחיש המרכזי, בכוח הקנייה של היום. לא הבטחה. ${term("real_return", "מהן ההנחות?")} הממוצע בקרן הוא ממוצע שנגבה בפועל, לא הצעה אישית.</p></div>`;
}

function runSlider(d, { sweep = true } = {}) {
  const root = $("#sheet-body .fslider"), range = $("#fs-range");
  const n = d.current_yearly.length;
  const W = 600, H = 250, L = 10, R = 10, T = 14, B = 26;
  const [lo, hi] = d.gap_range;   // from the server; used only to scale the drawing
  const x = (k) => L + (k / (n - 1)) * (W - L - R);
  const y = (v) => T + (1 - (v - lo) / ((hi - lo) || 1)) * (H - T - B);
  const line = (ys) => ys.map((v, k) => `${k ? "L" : "M"}${x(k).toFixed(1)} ${y(v).toFixed(1)}`).join("");
  const today = d.current_yearly;
  let shown = d.points[0].gap_yearly.slice(), raf = 0, sweeping = false;

  // age axis, drawn once
  const ageAt = (k) => d.start_age + 1 + k;
  const tickKs = [...new Set([0, ...Array.from({ length: n }, (_, k) => k).filter((k) => ageAt(k) % 10 === 0), n - 1])];
  $("#fs-grid").innerHTML = tickKs.map((k) => `<line x1="${x(k)}" x2="${x(k)}" y1="${T}" y2="${H - B}" class="fs-gl"/><text x="${x(k)}" y="${H - 7}" class="fs-tx" text-anchor="middle">${ageAt(k)}</text>`).join("");
  const axisY = (v, text, dy = -6) => `<line x1="${L}" x2="${W - R}" y1="${y(v)}" y2="${y(v)}" class="fs-gl"/><text x="${L + 6}" y="${y(v) + dy}" class="fs-tx">${text}</text>`;
  $("#fs-grid").insertAdjacentHTML("beforeend", axisY(0, "אין הפרש") + (hi > 0 ? axisY(hi, ils(hi), 16) : ""));

  function paint(ys) {
    const rev = [...ys.keys()].reverse();
    $("#fs-alt").setAttribute("d", line(ys));
    $("#fs-area").setAttribute("d", `${line(ys)}${rev.map((k) => `L${x(k).toFixed(1)} ${y(0).toFixed(1)}`).join("")}Z`);
    $("#fs-dot").setAttribute("cx", x(n - 1)); $("#fs-dot").setAttribute("cy", y(ys[n - 1]));
  }
  function tweenTo(target) {
    cancelAnimationFrame(raf);
    if (reducedMotion()) { shown = target.slice(); paint(shown); return; }
    const from = shown.slice(), t0 = performance.now();
    const step = (now) => {
      if (!root.isConnected) return;
      const u = Math.min(1, (now - t0) / SLIDER_TWEEN_MS), e = 1 - (1 - u) ** 3;
      shown = from.map((v, k) => v + (target[k] - v) * e);   // drawing only: the amounts shown come from the server
      paint(shown);
      if (u < 1) raf = requestAnimationFrame(step);
    };
    raf = requestAnimationFrame(step);
  }

  function show(i, { speak = false } = {}) {
    const p = d.points[i];
    const more = p.gap > 0 ? "יותר" : "פחות";
    $("#fs-big").innerHTML = p.gap === 0 ? "אין הפרש. אלה התנאים שלך היום." : `<span class="num">${N(ils(Math.abs(p.gap)))}</span> ${more}`;
    $("#fs-sub").textContent = p.gap === 0 ? "" : `${p.first_year_saving >= 0 ? "חיסכון" : "תוספת עלות"} בשנה הראשונה: ${ils(Math.abs(p.first_year_saving))}`;
    $("#fs-big").closest(".fslider").classList.toggle("worse", p.gap < 0);
    $("#fs-fees").innerHTML = `דמי ניהול במחוון: ${N(pct(p.accumulation_fee_pct))} מצבירה, ${N(pct(p.deposit_fee_pct))} מהפקדות. היום: ${N(pct(d.points[0].accumulation_fee_pct))} מצבירה, ${N(pct(d.points[0].deposit_fee_pct))} מהפקדות.`;
    range.setAttribute("aria-valuetext", `${pct(p.accumulation_fee_pct)} מצבירה ו-${pct(p.deposit_fee_pct)} מהפקדות. בגיל ${d.retirement_age}: ${p.gap === 0 ? "בלי הפרש" : `${ils(Math.abs(p.gap))} ${more}`}`);
    $("#fs-rows").innerHTML = [...Array(n).keys()].filter((k) => k % 5 === 0 || k === n - 1)
      .map((k) => `<tr><th scope="row">${ageAt(k)}</th><td class="n">${ils(today[k])}</td><td class="n">${ils(p.yearly[k])}</td><td class="n">${ils(p.gap_yearly[k])}</td></tr>`).join("");
    range.style.setProperty("--fill", `${(i / (d.points.length - 1)) * 100}%`);
    tweenTo(p.gap_yearly);
  }

  paint(shown);
  show(0);
  range.addEventListener("input", () => { sweeping = false; show(Number(range.value)); });
  document.querySelectorAll("#sheet-body .chip[data-at]").forEach((b) => b.addEventListener("click", () => {
    sweeping = false; range.value = b.dataset.at; show(Number(range.value)); announce($("#fs-big").innerText);
  }));

  // An invitation: once, the slider moves by itself from today's fees to the average (about two seconds), then stays.
  if (sweep && !reducedMotion()) {
    sweeping = true;
    const last = d.points.length - 1, t0 = performance.now();
    const tick = (now) => {
      if (!sweeping || !root.isConnected) return;
      const u = Math.min(1, (now - t0) / SLIDER_SWEEP_MS), i = Math.round(last * (1 - (1 - u) ** 2));
      if (i !== Number(range.value)) { range.value = i; show(i); }
      if (u < 1) requestAnimationFrame(tick); else sweeping = false;
    };
    setTimeout(() => requestAnimationFrame(tick), 500);
  }
}

SHEETS.slider = async () => {
  const res = state.result, c = res.calcs || {}, fund = res.scenarios?.compared_fund;
  if (!c.alt1_acc || !fund) { openSheet("מחוון דמי הניהול", "<p>אין נתוני שוק להשוואה, ולכן אין לאן להזיז את המחוון.</p>"); return; }
  openSheet("מחוון דמי הניהול", `<p class="sub" role="status">טוען את החישוב מהשרת…</p>`);
  const mine = sheet.current;
  const profile = { ...state.profile };
  delete profile.derived; delete profile.validation_errors;
  let d;
  try {
    d = await getJSON("/api/fee-slider", { method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ profile, deposit_fee_pct: c.alt1_dep.value, accumulation_fee_pct: c.alt1_acc.value }) });
    if (d.status !== "ok") throw new Error(d.error || "החישוב לא הושלם");
  } catch (e) {
    if (sheet.current === mine) { mine.html = `<div class="alert alert-error" role="alert"><span class="ms" aria-hidden="true">error</span><div>החישוב לא הושלם. ${esc(e.message)}. לא מוצגות תוצאות.</div></div>`; paintSheet(); }
    return;
  }
  if (sheet.current !== mine) return;   // the window was closed or replaced meanwhile
  let first = true;
  mine.html = sliderHTML(d, fund);
  mine.onOpen = () => { runSlider(d, { sweep: first }); first = false; };   // coming back from an explanation does not replay the invitation
  paintSheet();
  announce("המחוון מוכן");
};
