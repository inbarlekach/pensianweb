"use strict";
/* The squirrel: really walks (feet stepping, at a steady speed, facing where it goes). It walks to wherever
   the user clicks or presses, and stands beside that control without covering it. When nothing is being
   clicked it visits another part of the page now and then (in the side margin when there is one, otherwise on
   the top-left edge of the block, away from where the text starts). It can also be dragged anywhere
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
  // Walks to (x, y) at a steady speed, facing the way it goes. Takes longer for longer trips.
  let arrive = 0;
  const SPEED = 240;   // pixels per second
  function goTo(x, y) {
    const b = el.getBoundingClientRect();
    const dist = Math.hypot(x - b.left, y - b.top);
    if (dist < 6) return;
    walkTo(0);
    if (!place) { moveTo(b.left, b.top); void el.offsetWidth; }   // so that the first trip is animated too
    const secs = Math.min(3.5, Math.max(0.6, dist / SPEED));
    el.style.setProperty("--dur", `${secs}s`);
    el.classList.toggle("face-r", x > b.left + 4);
    el.classList.add("travel", "walk");
    moveTo(x, y);
    clearTimeout(arrive);
    arrive = setTimeout(() => { el.classList.remove("travel", "walk"); hop(); }, secs * 1000 + 50);
  }
  function visit() {
    const list = visitable();
    if (!list.length) return false;
    lastTarget = list[Math.floor(Math.random() * list.length)];
    goTo(...spotFor(lastTarget));
    return true;
  }

  // Where to stand next to a control: to its side, above or below it, never on top of it. The closest free spot wins.
  function spotBeside(r) {
    const w = el.offsetWidth, h = el.offsetHeight, gap = 8, nav = document.getElementById("bottomnav");
    const floor = (nav && !nav.hidden ? nav.getBoundingClientRect().top : innerHeight) - h - 4;
    const cx = r.left + r.width / 2 - w / 2, cy = r.top + r.height / 2 - h / 2;
    const cands = [[r.left - w - gap, cy], [r.right + gap, cy], [cx, r.top - h - gap], [cx, r.bottom + gap]];
    const free = (c) => c[0] >= 0 && c[0] <= innerWidth - w && c[1] >= 70 && c[1] <= floor;
    const me = el.getBoundingClientRect(), far = (c) => Math.hypot(c[0] - me.left, c[1] - me.top);
    const ok = cands.filter(free).sort((a, b) => far(a) - far(b))[0];
    if (ok) return ok;
    const c = cands.sort((a, b) => far(a) - far(b))[0];   // no free spot: the nearest one, kept on screen
    return [Math.max(0, Math.min(c[0], innerWidth - w)), Math.max(70, Math.min(c[1], floor))];
  }
  // It follows what the user clicks or presses (a click also comes from Enter and Space on a button).
  document.addEventListener("click", (e) => {
    if (still() || drag || !(e.target instanceof Element) || el.contains(e.target)) return;
    if (e.target.closest("dialog, #a11y-menu")) return;
    const c = e.target.closest("button, a, input, select, textarea, label, summary, [role=button], [data-goto], [data-sheet]");
    let r = c ? c.getBoundingClientRect() : null;
    if (!r || !r.width) r = { left: e.clientX, right: e.clientX + 1, top: e.clientY, bottom: e.clientY + 1, width: 1, height: 1 };
    if (e.clientX === 0 && e.clientY === 0 && !c) return;   // a click made by a script, with no place
    pausedUntil = Math.max(pausedUntil, Date.now() + 12000);
    lastTarget = c;
    goTo(...spotBeside(r));
  }, true);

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
