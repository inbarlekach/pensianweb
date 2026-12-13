"use strict";
/* Accessibility menu: visitor display preferences.
   Loaded in <head> (not deferred) so saved preferences apply before the first paint.
   The menu is an ADDITION. It does not replace building every screen accessibly.
   Preferences are per browser (localStorage), so they also apply on the login screen. */
(function () {
  const KEY = "pension-a11y";
  const TEXT_LEVELS = ["רגיל", "גדול (115%)", "גדול מאוד (130%)", "הכי גדול (150%)"];
  // option -> attribute set on <html>
  const TOGGLES = {
    links: "data-links", contrast: "data-contrast", spacing: "data-spacing", font: "data-font",
    headings: "data-headings", blackCursor: "data-black-cursor", bigCursor: "data-big-cursor", motion: "data-motion",
  };
  const VALUES = { contrast: "high", motion: "off" };
  const root = document.documentElement;
  let prefs = read();

  function read() {
    const clean = { text: 0 };
    try {
      const raw = JSON.parse(localStorage.getItem(KEY) || "{}");
      for (const k of Object.keys(TOGGLES)) clean[k] = raw[k] === true;
      if (Number.isInteger(raw.text) && raw.text >= 0 && raw.text < TEXT_LEVELS.length) clean.text = raw.text;
    } catch { /* storage unavailable or corrupt: start with the defaults */ }
    return clean;
  }
  function save() {
    try { localStorage.setItem(KEY, JSON.stringify(prefs)); } catch { /* applies for this page view only */ }
  }
  function apply() {
    for (const [k, attr] of Object.entries(TOGGLES)) {
      if (prefs[k]) root.setAttribute(attr, VALUES[k] || "on"); else root.removeAttribute(attr);
    }
    if (prefs.text) root.setAttribute("data-text", String(prefs.text)); else root.removeAttribute("data-text");
  }
  apply();

  document.addEventListener("DOMContentLoaded", () => {
    const menu = document.getElementById("a11y-menu");
    const tiles = [...menu.querySelectorAll("[data-a11y-opt]")];
    const say = (t) => {
      // The page announcer sits outside this modal dialog, so the menu has its own.
      const el = document.getElementById("a11y-menu-status");
      el.textContent = "";
      setTimeout(() => { el.textContent = t; }, 60);
    };
    const label = (b) => b.querySelector(".t").textContent;

    function render() {
      for (const b of tiles) {
        const k = b.dataset.a11yOpt;
        const state = b.querySelector(".s");
        if (k === "text") {
          state.textContent = TEXT_LEVELS[prefs.text];
          b.classList.toggle("active", prefs.text > 0);
        } else {
          b.setAttribute("aria-pressed", String(!!prefs[k]));
          b.classList.toggle("active", !!prefs[k]);
          state.textContent = prefs[k] ? "✓ פעיל" : "כבוי";
        }
      }
    }
    function changed() {
      apply(); save(); render();
      // an open chart reads its colours from the theme, so draw it again
      if (typeof window.redrawOpenChart === "function") window.redrawOpenChart();
    }
    function openMenu() {
      if (!menu.open) { render(); menu.showModal(); }
    }

    tiles.forEach((b) => b.addEventListener("click", () => {
      const k = b.dataset.a11yOpt;
      if (k === "text") prefs.text = (prefs.text + 1) % TEXT_LEVELS.length;
      else prefs[k] = !prefs[k];
      changed();
      say(`${label(b)}: ${k === "text" ? TEXT_LEVELS[prefs.text] : prefs[k] ? "פעיל" : "כבוי"}`);
    }));
    document.getElementById("a11y-reset").addEventListener("click", () => {
      prefs = { text: 0 };
      changed();
      say("כל הגדרות הנגישות אופסו");
    });
    document.getElementById("a11y-open").addEventListener("click", openMenu);
    document.getElementById("a11y-close").addEventListener("click", () => menu.close());
    menu.addEventListener("click", (e) => { if (e.target === menu) menu.close(); });
    // Alt+A opens and closes. e.code works on a Hebrew keyboard too; AltGr (Ctrl+Alt) is ignored.
    document.addEventListener("keydown", (e) => {
      if (!e.altKey || e.ctrlKey || e.metaKey || e.code !== "KeyA") return;
      e.preventDefault();
      if (menu.open) menu.close(); else openMenu();
    });
    render();
  });
})();
