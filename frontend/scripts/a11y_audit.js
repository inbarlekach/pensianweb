/* Browser accessibility audit (axe-core) over every screen and window, in both themes.
   Run on the LOCAL dev server only: paste into the browser console (or the preview's JS
   tool). It registers a throwaway account with a random password if signed out.
   Returns {violations, checked}. An empty "violations" object is required before merging.
   It finds only part of the WCAG problems: also do the keyboard check in CLAUDE.md. */
(async () => {
  if (!["localhost", "127.0.0.1"].includes(location.hostname)) throw new Error("local dev server only");
  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
  if (!window.axe) {
    await new Promise((res, rej) => {
      const s = document.createElement("script");
      s.src = "https://cdnjs.cloudflare.com/ajax/libs/axe-core/4.10.2/axe.min.js";
      s.onload = res; s.onerror = rej; document.head.appendChild(s);
    });
  }
  const found = {}, checked = [];
  async function run(label) {
    await sleep(500);
    const r = await axe.run(document, { runOnly: { type: "tag", values: ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa", "best-practice"] } });
    checked.push(label);
    for (const v of r.violations) {
      found[v.id] ??= { impact: v.impact, help: v.help, where: [] };
      for (const n of v.nodes.slice(0, 3)) found[v.id].where.push(`${label} ${n.target.join(" ")}`);
    }
  }
  const themes = ["light", "dark"];
  if (!state.user) {
    for (const t of themes) {
      applyTheme(t, { persist: false });
      await run(`${t}:auth-login`);
      setAuthMode("register"); await run(`${t}:auth-register`);
      authFail("בדיקת הודעת שגיאה", "password"); await run(`${t}:auth-error`);
      setAuthMode("login");
    }
    setAuthMode("register");
    document.querySelector("#auth-username").value = "a11y_" + Date.now().toString(36);
    document.querySelector("#auth-password").value = crypto.randomUUID();
    document.querySelector("#auth-form").requestSubmit();
    await sleep(2500);
  }
  for (const t of themes) {
    applyTheme(t, { persist: false });
    go("entry"); await run(`${t}:entry`);
    if (!state.unlocked.has("profile")) { document.querySelector("#btn-connect").click(); await sleep(2800); }
    go("profile"); await run(`${t}:profile`);
    if (!state.result) { document.querySelector("#btn-analyze").click(); await sleep(4500); }
    go("results"); await run(`${t}:results`);
    for (const k of ["paying", "market", "future", "race", "slider", "whatif", "message", "steps", "facts", "sources", "glossary", "accessibility"]) {
      SHEETS[k](); await sleep(500);
      if (k === "whatif") { document.querySelector("#wi-submit").click(); await sleep(700); }
      await run(`${t}:window-${k}`);
      document.querySelector("#sheet").close();
    }
    go("survey"); await run(`${t}:survey`);
    document.querySelector("#a11y-open").click(); await run(`${t}:a11y-menu`);
    document.querySelector("#a11y-menu").close();
  }
  // accessibility-menu preferences: high contrast on every screen and the main windows, then restore
  const saved = localStorage.getItem("pension-a11y");
  const opt = (k) => document.querySelector(`[data-a11y-opt="${k}"]`).click();
  document.querySelector("#a11y-reset").click();
  for (const k of ["contrast", "links", "headings"]) opt(k);
  for (const s of ["entry", "profile", "results", "survey"]) { go(s); await run(`high-contrast:${s}`); }
  go("results");
  for (const k of ["paying", "market", "future", "race", "slider", "whatif", "message", "steps", "facts", "sources", "accessibility"]) { SHEETS[k](); await run(`high-contrast:window-${k}`); document.querySelector("#sheet").close(); }
  document.querySelector("#a11y-open").click(); await run("high-contrast:a11y-menu"); document.querySelector("#a11y-menu").close();
  document.querySelector("#a11y-reset").click();
  if (saved) localStorage.setItem("pension-a11y", saved);
  return { violations: found, checked: checked.length };
})()
