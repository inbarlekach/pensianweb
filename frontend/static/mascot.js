"use strict";
/* The squirrel: takes short walks by itself, and can be dragged anywhere (mouse, touch, arrow keys).
   Its place is remembered in this browser. It stays still when motion is reduced or paused. */
(() => {
  const el = document.getElementById("mascot");
  if (!el) return;
  const KEY = "pension-mascot";
  const still = () => document.documentElement.dataset.motion === "off" || matchMedia("(prefers-reduced-motion: reduce)").matches;
  let place = null;    // { x, y } as fractions of the free space; null = the default corner
  let drag = null, step = 0;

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
    if (drag.moved) keep();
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
      keep();
    } else if (e.key === "Enter" || e.key === " ") { e.preventDefault(); hop(); }
  });
  el.addEventListener("animationend", (e) => { if (e.animationName === "m-hop") el.classList.remove("hop"); });
  addEventListener("resize", () => { walkTo(0); render(); });

  // A short stroll now and then, always close to where it was left.
  setInterval(() => {
    if (still()) { if (step) walkTo(0); return; }
    if (drag || document.hidden || el.matches(":hover, :focus-visible") || document.querySelector("dialog[open]")) return;
    const left = el.getBoundingClientRect().left - step, reach = innerWidth >= 1040 ? 70 : 26;
    const to = Math.round(Math.max(-left, Math.min(room().w - left, (Math.random() * 2 - 1) * reach)));
    if (Math.abs(to - step) < 10) { hop(); return; }
    el.classList.add("walk");
    walkTo(to);
    setTimeout(() => el.classList.remove("walk"), 1500);
  }, 5000);

  render();
})();
