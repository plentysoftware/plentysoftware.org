// The Accessibility panel and the phone menu. Choices stay on this device (localStorage); nothing is sent anywhere.
(() => {
  const root = document.documentElement;
  const KEY = "plenty-a11y";
  const read = () => { try { return JSON.parse(localStorage.getItem(KEY)) || {}; } catch { return {}; } };
  const save = (s) => { try { localStorage.setItem(KEY, JSON.stringify(s)); } catch { /* private mode: still works for this page */ } };
  let st = read();
  const apply = () => {
    root.classList.toggle("t-large", st.size === 1);
    root.classList.toggle("t-larger", st.size === 2);
    for (const k of ["hc", "rm", "ul", "ls"]) root.classList.toggle(k, !!st[k]);
    for (const b of document.querySelectorAll(".sizes button")) b.setAttribute("aria-checked", String(Number(b.dataset.size) === (st.size || 0)));
    for (const b of document.querySelectorAll(".switch")) b.setAttribute("aria-checked", String(!!st[b.dataset.key]));
  };
  apply();
  document.addEventListener("DOMContentLoaded", () => {
    apply();
    const panel = document.getElementById("a11y");
    const open = document.getElementById("a11y-btn");
    const menu = document.getElementById("menu-btn");
    const nav = document.getElementById("nav");
    const show = (on) => { panel.hidden = !on; open.setAttribute("aria-expanded", String(on)); if (on) panel.querySelector("button").focus(); };
    open?.addEventListener("click", () => show(panel.hidden));
    menu?.addEventListener("click", () => { const on = !nav.classList.contains("open"); nav.classList.toggle("open", on); menu.setAttribute("aria-expanded", String(on)); });
    document.addEventListener("keydown", (e) => {
      if (e.key !== "Escape") return;
      if (!panel.hidden) { show(false); open.focus(); }
      if (nav.classList.contains("open")) { nav.classList.remove("open"); menu.setAttribute("aria-expanded", "false"); menu.focus(); }
    });
    document.addEventListener("click", (e) => { if (!panel.hidden && !panel.contains(e.target) && !open.contains(e.target)) show(false); });
    for (const b of document.querySelectorAll(".sizes button")) b.addEventListener("click", () => { st.size = Number(b.dataset.size); save(st); apply(); });
    for (const b of document.querySelectorAll(".switch")) b.addEventListener("click", () => { st[b.dataset.key] = !st[b.dataset.key]; save(st); apply(); });
    panel.querySelector(".reset")?.addEventListener("click", () => { st = {}; save(st); apply(); });
  });
})();
