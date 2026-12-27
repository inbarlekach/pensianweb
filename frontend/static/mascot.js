"use strict";
/* The squirrel: travels from one part of the page to the next by itself (it stands in the side margin
   when there is one, otherwise it sits on the top-left edge of the block, away from where the text starts), and can be dragged anywhere
   (mouse, touch, arrow keys). Where the user leaves it is remembered in this browser, and after that
   it keeps still for a while. It stays still when motion is reduced or paused, while a window is open,
   and while it is hovered or focused. It never takes focus and never announces anything. */
(() => {
  const el = document.getElementById("mascot");
  if (!el) return;
  const KEY = "pension-mascot";
  const still = () => document.documentElement.dataset.motion === "off" || matchMedia("(prefers-reduced-motion: reduce)").matches;
  let place = null;    // { x, y } as fractions of the free space; null = the default corner
  let drag = null, step = 0, lastTarget = null, pausedUntil = 0;
  const PAUSE_AFTER_USER_MS = 30000;

  try { const p = JSON.parse(localStorage.getItem(KEY)); if (p && p.x >= 0 && p.x <= 1 && p.y >= 0 && p.y <= 1) place = p; } catch { /* default corner */ }

  const room = () => ({ w: Math.max(1, innerWidth - el.offsetWidth), h: Math.max(1, innerHeight - el.offsetHeight) });
  function walkTo(dx) { step = dx; el.style.setProperty("--walk", `${dx}px`); }
  function render() {
    if (!place) { el.style.left = el.style.top = el.style.bottom = ""; return; }
    const r = room();
    el.style.left = `${place.x * r.w}px`;
    el.style.top = `${place.y * r.h}px`;
    el.style.bottom = "auto";
  }
  function moveTo(x, y) {
    const r = room();
    place = { x: Math.min(1, Math.max(0, x / r.w)), y: Math.min(1, Math.max(0, y / r.h)) };
    render();
  }
  function keep() { try { localStorage.setItem(KEY, JSON.stringify(place)); } catch { /* not remembered */ } }
  function hop() {
    if (still()) return;
    el.classList.remove("hop"); void el.offsetWidth; el.classList.add("hop");
  }

  el.addEventListener("pointerdown", (e) => {
    if (e.button) return;
    const b = el.getBoundingClientRect();
    drag = { dx: e.clientX - b.left, dy: e.clientY - b.top, x0: e.clientX, y0: e.clientY, moved: false };
    el.setPointerCapture(e.pointerId);
  });
  el.addEventListener("pointermove", (e) => {
    if (!drag) return;
    if (!drag.moved && Math.hypot(e.clientX - drag.x0, e.clientY - drag.y0) < 5) return;
    if (!drag.moved) { drag.moved = true; el.classList.add("held"); walkTo(0); }
    moveTo(e.clientX - drag.dx, e.clientY - drag.dy);
  });
  const drop = () => {
    if (!drag) return;
    if (drag.moved) { keep(); pausedUntil = Date.now() + PAUSE_AFTER_USER_MS; }
    drag = null;
    el.classList.remove("held");
    hop();
  };
  el.addEventListener("pointerup", drop);
  el.addEventListener("pointercancel", drop);
  el.addEventListener("keydown", (e) => {
    const d = { ArrowLeft: [-24, 0], ArrowRight: [24, 0], ArrowUp: [0, -24], ArrowDown: [0, 24] }[e.key];
    if (d) {
      e.preventDefault();
      const b = el.getBoundingClientRect();
      el.classList.add("held"); walkTo(0);
      moveTo(b.left + d[0], b.top + d[1]);
      requestAnimationFrame(() => el.classList.remove("held"));
      keep(); pausedUntil = Date.now() + PAUSE_AFTER_USER_MS;
    } else if (e.key === "Enter" || e.key === " ") { e.preventDefault(); hop(); }
  });
  el.addEventListener("animationend", (e) => { if (e.animationName === "m-hop") el.classList.remove("hop"); });
  addEventListener("resize", () => { walkTo(0); render(); });

  // Parts of the page worth visiting: the blocks of the screen that is showing now and are in view.
  const TARGETS = "main .verdict, main .card, main .kpi, main .tilebtn, main .tile, main h2, main .btn-primary";
  function visitable() {
    const floor = (() => { const n = document.getElementById("bottomnav"); return n && !n.hidden ? n.getBoundingClientRect().top : innerHeight; })();
    return [...document.querySelectorAll(TARGETS)].filter((t) => {
      if (t === lastTarget || t.closest("[hidden], dialog:not([open])")) return false;
      const r = t.getBoundingClientRect();
      return r.width > 80 && r.height > 24 && r.top >= 0 && r.top < floor - el.offsetHeight && r.bottom > 40;
    });
  }
  // Where to stand for a block: in the margin beside it if there is room, else on its top edge.
  function spotFor(t) {
    const r = t.getBoundingClientRect(), w = el.offsetWidth, h = el.offsetHeight;
    const nav = document.getElementById("bottomnav");
    const floor = (nav && !nav.hidden ? nav.getBoundingClientRect().top : innerHeight) - h - 6;
    const colLeft = document.querySelector("main").getBoundingClientRect().left;
    let x, y;
    if (colLeft - w - 10 >= 0) { x = colLeft - w - 10; y = r.top + Math.min(r.height / 2, 140) - h / 2; }
    else { x = r.left + 10; y = r.top - h + 8; }   // the left end: in a right-to-left page the text starts on the right
    return [Math.max(0, Math.min(x, innerWidth - w)), Math.max(70, Math.min(y, floor))];
  }
  function visit() {
    const list = visitable();
    if (!list.length) return false;
    lastTarget = list[Math.floor(Math.random() * list.length)];
    const [x, y] = spotFor(lastTarget);
    walkTo(0);
    if (!place) { const b = el.getBoundingClientRect(); moveTo(b.left, b.top); void el.offsetWidth; }   // so that the first trip is animated too
    el.classList.add("travel", "walk");
    moveTo(x, y);
    setTimeout(() => { el.classList.remove("travel", "walk"); hop(); }, 1500);
    return true;
  }

  // Every few seconds: visit another part of the page, or take a short stroll if there is nothing to visit.
  setInterval(() => {
    if (still()) { if (step) walkTo(0); return; }
    if (drag || Date.now() < pausedUntil || document.hidden || el.matches(":hover, :focus-visible") || document.querySelector("dialog[open]")) return;
    if (visit()) return;
    const left = el.getBoundingClientRect().left - step, reach = innerWidth >= 1040 ? 70 : 26;
    const to = Math.round(Math.max(-left, Math.min(room().w - left, (Math.random() * 2 - 1) * reach)));
    if (Math.abs(to - step) < 10) { hop(); return; }
    el.classList.add("walk");
    walkTo(to);
    setTimeout(() => el.classList.remove("walk"), 1500);
  }, 7000);

  render();
})();
