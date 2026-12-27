"use strict";
/* The money race: the same person with two fee levels, from today to retirement.
   Both squirrels run side by side. The one with today's fees has a hole in the sack: every coin
   that drops is a fixed part of the gap. The server decides the coin's worth and the drop ages
   (tools.money_race); this file only animates them and shows amounts that came from the server. */
const RACE_MS = 14000;

const raceItem = (res) => res.scenarios?.items.find((i) => i.scenario === "central");
function canRace(res) {
  return !!raceItem(res)?.race && !(res.findings || []).some((f) => f.finding_id === "F-no-gap");
}

const COIN = '<svg viewBox="0 0 32 32" aria-hidden="true" focusable="false"><circle cx="16" cy="16" r="15.500" fill="#b9771a"/><circle cx="16" cy="15" r="14.500" fill="#f8c65a"/><circle cx="16" cy="15" r="11.200" fill="none" stroke="#d9942a" stroke-width="1.400"/><path d="M11 20.500V10.500H14.500Q17.200 10.500 17.200 13.300V17M21 9.500V19.500H17.500Q14.800 19.500 14.800 16.700V13" fill="none" stroke="#7a4509" stroke-width="2.100" stroke-linecap="round" stroke-linejoin="round"/></svg>';

function runnerSVG(hole) {
  const squirrel = document.querySelector("#mascot svg").innerHTML;
  return `<svg viewBox="0 0 165 120" aria-hidden="true" focusable="false">
    <g transform="rotate(-14 118 46)"><rect x="106" y="34" width="25" height="30" rx="2.500" fill="#4f9a6b"/><rect x="109" y="37" width="19" height="24" rx="1.500" fill="none" stroke="#d8f0df" stroke-width="1.300"/><circle cx="118.500" cy="46" r="4.500" fill="#d8f0df"/></g>
    <g transform="rotate(12 134 44)"><rect x="123" y="33" width="24" height="30" rx="2.500" fill="#5b8fc4"/><rect x="126" y="36" width="18" height="24" rx="1.500" fill="none" stroke="#e1eefa" stroke-width="1.300"/><circle cx="135" cy="45" r="4.500" fill="#e1eefa"/></g>
    <g stroke="#b9771a" stroke-width="1.500" fill="#f8c65a"><circle cx="115" cy="56" r="7"/><circle cx="137" cy="56" r="7"/><circle cx="126" cy="54" r="8"/></g>
    <path d="M104 116C90 112 92 78 110 66L106 52Q126 60 146 52L141 66C162 78 166 110 150 116Z" fill="#b98a55"/>
    <path d="M107 67Q126 74 144 67" fill="none" stroke="#7b4a22" stroke-width="5" stroke-linecap="round"/>
    ${hole ? '<path d="M132 100L140 94L150 99L152 109L142 114L134 110Z" fill="#4a2c14"/><path d="M130 98L136 102M151 95L148 101M154 111L148 109" stroke="#e8cfa6" stroke-width="2.500" stroke-linecap="round"/>'
    : '<path d="M118 92L128 102L146 82" fill="none" stroke="#fff1e4" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>'}
    ${squirrel}</svg>`;
}

function raceHTML(s, it, p) {
  const r = it.race, end = p.planned_retirement_age, start = s.start_age;
  const at = (age) => (age - start) / (end - start);
  const ticks = [];
  for (let a = Math.ceil((start + 1) / 5) * 5; a < end - 3; a += 5) ticks.push(`<span style="--p:${at(a)}">${a}</span>`);
  const lane = (cls, title, sub, hole) => `<div class="lane ${cls}">
      <div class="lane-top"><div><b>${title}</b><span>${sub}</span></div><span class="lane-sum num"></span></div>
      <div class="track"><div class="drops"></div><div class="runner"><div class="bob">${runnerSVG(hole)}</div></div></div></div>`;
  const label = `מרוץ בין שני סנאים מגיל ${start} עד ${end}. הסנאי עם דמי הניהול שלך היום מאבד בדרך ${r.drop_ages.length} מטבעות, וכל מטבע שווה ${ils(r.unit_ils)}. ${r.last_decade} מהם נופלים בעשר השנים האחרונות. הסנאי עם דמי הניהול הנמוכים יותר לא מאבד מטבעות.`;
  return `<div class="race">
    <p class="race-key">${COIN}<span>כל מטבע שנופל הוא ${N(ils(r.unit_ils))} פחות בחיסכון לפרישה</span></p>
    <div class="race-scene" role="img" aria-label="${esc(label)}">
      <div class="race-age">גיל <b></b></div>
      ${lane("low", "דמי ניהול נמוכים יותר", `כמו הממוצע ב${esc(s.compared_fund)}`, false)}
      ${lane("mine", "דמי הניהול שלך היום", `${pct(p.accumulation_fee_pct)} מצבירה, ${pct(p.deposit_fee_pct)} מהפקדות`, true)}
      <div class="axis"><span class="edge" style="--p:0">${start}</span>${ticks.join("")}<span class="edge" style="--p:1">${end}</span></div>
    </div>
    <div class="race-end"><p class="race-big" aria-hidden="true"></p><p class="race-txt" role="status"></p></div>
    <div class="race-ctl"><button type="button" class="btn btn-primary" id="race-message" data-sheet="message" hidden>לסתום את החור: הודעה לקרן</button><button type="button" class="btn btn-ghost" id="race-btn"></button></div>
    <p class="fine">התרחיש המרכזי, בכוח הקנייה של היום. הערכה לפי הנחות, לא הבטחה. ${term("real_return", "מהן ההנחות?")}</p></div>`;
}

function runRace(s, it, p) {
  const root = $("#sheet-body .race"), r = it.race;
  const years = it.current_yearly.length, start = s.start_age;
  const btn = $("#race-btn"), big = root.querySelector(".race-big"), txt = root.querySelector(".race-txt"), msg = $("#race-message");
  const [low, mine] = root.querySelectorAll(".lane");
  const drops = mine.querySelector(".drops");
  let t = 0, last = 0, dropped = 0, shownAge = -1, playing = false;

  const button = (icon, text) => { btn.innerHTML = `<span class="ms" aria-hidden="true">${icon}</span> ${text}`; };
  // Amounts are the server's year-end balances; before the first year, today's balance.
  const sum = (list, y) => ils(y < 1 ? p.accumulated_balance : list[Math.min(y, years) - 1]);

  const count = () => { big.textContent = dropped === 0 ? "עוד לא נפל מטבע" : dropped === 1 ? "נפל מטבע אחד" : `נפלו ${dropped} מטבעות`; };

  function draw() {
    const pos = Math.min(1, t / RACE_MS), age = start + pos * years;
    root.style.setProperty("--at", pos);
    if (Math.floor(age) !== shownAge) {
      shownAge = Math.floor(age + 1e-6);
      root.querySelector(".race-age b").textContent = shownAge;
      low.querySelector(".lane-sum").textContent = sum(it.alternative_yearly, shownAge - start);
      mine.querySelector(".lane-sum").textContent = sum(it.current_yearly, shownAge - start);
    }
    while (dropped < r.drop_ages.length && age + 1e-6 >= r.drop_ages[dropped]) {
      const twin = r.drop_ages.slice(0, dropped).filter((a) => a === r.drop_ages[dropped]).length;   // same year: stack them
      drops.querySelector("i")?.remove();   // only the latest amount floats
      const p01 = (r.drop_ages[dropped] - start) / years;
      drops.insertAdjacentHTML("beforeend", `<span class="coin" style="--p:${p01};--up:${twin}">${COIN}</span><i style="--p:${p01}">${ils(r.unit_ils)}-</i>`);
      dropped += 1; count();
    }
  }
  function finish() {
    t = RACE_MS; draw(); playing = false;
    root.classList.remove("running"); root.classList.add("done");
    button("refresh", "עוד פעם");
    big.removeAttribute("aria-hidden");
    msg.hidden = !state.result.fund_message;
    txt.innerHTML = `ההפרש בגיל ${p.planned_retirement_age}: כ-${N(ils(it.gap))}.${r.last_decade > r.drop_ages.length / 2 ? ` ${r.last_decade} מהמטבעות נפלו בעשר השנים האחרונות: ככל שהחיסכון גדל, אותו אחוז לוקח יותר.` : ""}`;
  }
  function frame(now) {
    if (!playing || !root.isConnected) return;   // paused, or the window was closed
    t += Math.min(60, now - last); last = now;   // a hidden tab does not jump ahead
    if (t >= RACE_MS) { finish(); return; }
    draw();
    requestAnimationFrame(frame);
  }
  function play() { playing = true; last = performance.now(); root.classList.add("running"); button("pause", "עצירה"); requestAnimationFrame(frame); }
  function reset() { t = 0; dropped = 0; shownAge = -1; drops.innerHTML = ""; txt.textContent = ""; big.setAttribute("aria-hidden", "true"); msg.hidden = true; count(); root.classList.remove("done"); draw(); }

  btn.addEventListener("click", () => {
    if (playing) { playing = false; root.classList.remove("running"); button("animation", "המשך"); return; }
    if (t >= RACE_MS) reset();
    if (reducedMotion()) finish(); else play();
  });
  if (reducedMotion()) { finish(); btn.hidden = true; } else { count(); draw(); play(); }
}

SHEETS.race = () => {
  const res = state.result, s = res.scenarios, p = state.profile;
  if (!canRace(res)) { openSheet("מרוץ הכסף", "<p>אין פער ברור בדמי הניהול, אז אין מרוץ.</p>"); return; }
  const it = raceItem(res);
  openSheet("מרוץ הכסף", raceHTML(s, it, p), () => runRace(s, it, p));
};
