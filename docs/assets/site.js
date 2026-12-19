/* SPDX-License-Identifier: MIT */
"use strict";

(() => {
  const root = document.documentElement;
  root.classList.remove("no-js");

  const THEME_KEYS = ["oaw_theme_v99", "quiet-ui-site-theme", "gmail_skill_theme"];
  const THEMES = {
    white: { colorScheme: "light", themeColor: "#FFFFFF" },
    paper: { colorScheme: "light", themeColor: "#F6F4EF" },
    "dark-paper": { colorScheme: "dark", themeColor: "#141312" },
    dark: { colorScheme: "dark", themeColor: "#090D16" },
  };
  const POPOVER_IDS = ["oawContextPopover", "oawPillarPopover", "oawUserPopover"];
  const THEME_SEL = ".oaw-theme-opt, button[data-theme], [data-theme-opt], [data-theme-value], [data-oaw-theme]";
  const params = new URLSearchParams(window.location.search);

  const normTheme = (v) => { const k = typeof v === "string" ? v.trim().toLowerCase() : ""; return Object.prototype.hasOwnProperty.call(THEMES, k) ? k : null; };
  const readTheme = () => {
    try { for (const k of THEME_KEYS) { const h = normTheme(window.localStorage.getItem(k)); if (h) return h; } } catch { /* blocked */ }
    return null;
  };
  const saveTheme = (t) => { try { THEME_KEYS.forEach((k) => window.localStorage.setItem(k, t)); } catch { /* ignore */ } };
  const setMeta = (name, content) => {
    let el = document.querySelector(`meta[name="${name}"]`);
    if (!el && document.head) { el = Object.assign(document.createElement("meta"), { name }); document.head.appendChild(el); }
    el?.setAttribute("content", content);
  };
  const btnTheme = (el) => normTheme(el.getAttribute("data-theme") || el.getAttribute("data-theme-opt") || el.getAttribute("data-theme-value") || el.getAttribute("data-oaw-theme"));

  const applyTheme = (candidate, persist = false, source = "init") => {
    const theme = normTheme(candidate) || "white";
    const meta = THEMES[theme];
    root.setAttribute("data-theme", theme);
    root.style.colorScheme = meta.colorScheme;
    setMeta("color-scheme", meta.colorScheme);
    setMeta("theme-color", meta.themeColor);
    document.querySelectorAll(THEME_SEL).forEach((btn) => {
      const t = btnTheme(btn);
      if (t) { btn.setAttribute("aria-pressed", String(t === theme)); btn.classList.toggle("is-active", t === theme); }
    });
    if (persist) saveTheme(theme);
    window.dispatchEvent(new CustomEvent("oaw:theme-change", { detail: { theme, colorScheme: meta.colorScheme, source } }));
  };

  const qTheme = normTheme(params.get("theme"));
  applyTheme(qTheme || readTheme() || normTheme(root.getAttribute("data-theme")) || "white", Boolean(qTheme), qTheme ? "query" : "init");
  document.addEventListener("click", (ev) => {
    const btn = ev.target.closest?.(THEME_SEL);
    const next = btn ? btnTheme(btn) : null;
    if (next) applyTheme(next, true, "control");
  });
  window.addEventListener("storage", (ev) => {
    const next = THEME_KEYS.includes(ev.key) ? normTheme(ev.newValue) : null;
    if (next && next !== root.getAttribute("data-theme")) applyTheme(next, false, "storage");
  });

  const hasNative = typeof HTMLElement !== "undefined" && "popover" in HTMLElement.prototype && typeof HTMLElement.prototype.showPopover === "function";
  const supportsAnchor = typeof CSS !== "undefined" && typeof CSS.supports === "function" && CSS.supports("position-area: block-end");
  const clampPopover = (el, trigger) => {
    if (!el) return;
    const vw = document.documentElement.clientWidth || window.innerWidth, vh = window.innerHeight, pad = 8;
    if (supportsAnchor) {
      el.style.position = el.style.inset = el.style.margin = el.style.top = el.style.left = el.style.maxInlineSize = "";
      el.style.positionArea = "";
    }
    const r = el.getBoundingClientRect();
    if (!r.width && !r.height) return;
    if (supportsAnchor && r.left >= pad && r.top >= pad && r.right <= vw - pad && r.bottom <= vh - pad) return;
    Object.assign(el.style, { position: "fixed", positionArea: "none", inset: "auto", margin: "0", maxInlineSize: `${Math.max(180, vw - pad * 2)}px` });
    const tr = trigger?.getBoundingClientRect();
    let top = tr ? tr.bottom + 6 : pad;
    if (top + r.height > vh - pad && tr && tr.top - r.height - 6 >= pad) top = tr.top - r.height - 6;
    const left = tr ? (tr.left + tr.width / 2 > vw / 2 ? tr.right - r.width : tr.left) : pad;
    el.style.top = `${Math.round(Math.max(pad, Math.min(top, vh - r.height - pad)))}px`;
    el.style.left = `${Math.round(Math.max(pad, Math.min(left, vw - r.width - pad)))}px`;
  };

  const popovers = POPOVER_IDS.map((id) => {
    const el = document.getElementById(id);
    return el ? { id, el, trigger: document.querySelector(`[popovertarget="${id}"], [aria-controls="${id}"]`) } : null;
  }).filter(Boolean);
  let active = null;
  const isOpen = (el) => (hasNative ? el.matches(":popover-open") : el.classList.contains("is-open"));
  const closeEntry = (entry, refocus = false) => {
    if (!entry) return;
    if (hasNative) { try { if (entry.el.matches(":popover-open")) entry.el.hidePopover(); } catch { /* noop */ } }
    else { entry.el.classList.remove("is-open"); entry.el.hidden = true; }
    entry.trigger?.setAttribute("aria-expanded", "false");
    if (active === entry) active = null;
    if (refocus) entry.trigger?.focus();
  };

  popovers.forEach((entry) => {
    const { el, trigger } = entry;
    if (hasNative) {
      el.addEventListener("toggle", (ev) => {
        const open = ev.newState === "open";
        trigger?.setAttribute("aria-expanded", String(open));
        if (open) { active = entry; return void window.requestAnimationFrame(() => clampPopover(el, trigger)); }
        const refocus = active === entry && (document.activeElement === document.body || el.contains(document.activeElement));
        if (active === entry) active = null;
        if (refocus) trigger?.focus();
      });
    } else if (trigger) {
      el.hidden = true;
      trigger.setAttribute("aria-expanded", "false");
      trigger.addEventListener("click", (ev) => {
        ev.preventDefault();
        const opening = !isOpen(el);
        popovers.forEach((o) => { if (o !== entry) closeEntry(o); });
        if (!opening) return closeEntry(entry, true);
        el.hidden = false;
        el.classList.add("is-open");
        trigger.setAttribute("aria-expanded", "true");
        active = entry;
        window.requestAnimationFrame(() => clampPopover(el, trigger));
      });
    }
  });
  document.addEventListener("click", (ev) => {
    if (active && isOpen(active.el) && !active.el.contains(ev.target) && !popovers.some((p) => p.trigger?.contains(ev.target))) closeEntry(active);
  });
  document.addEventListener("keydown", (ev) => { if (ev.key === "Escape" && active && isOpen(active.el)) { ev.preventDefault(); closeEntry(active, true); } });
  window.addEventListener("resize", () => { if (active && isOpen(active.el)) clampPopover(active.el, active.trigger); }, { passive: true });

  const copyTimers = new WeakMap();
  let lastCopyMsg = "";
  const copyText = async (text) => {
    if (navigator.clipboard?.writeText && window.isSecureContext) {
      try { await navigator.clipboard.writeText(text); return true; } catch { /* fallback */ }
    }
    const prevFocus = document.activeElement instanceof HTMLElement ? document.activeElement : null;
    const ta = Object.assign(document.createElement("textarea"), { value: text });
    ta.setAttribute("readonly", "");
    ta.setAttribute("aria-hidden", "true");
    ta.style.cssText = "position:fixed;opacity:0;inset-inline-start:-9999px";
    let ok = false;
    try {
      document.body.appendChild(ta);
      ta.select();
      ok = document.execCommand("copy");
    } catch {
      ok = false;
    } finally {
      ta.remove();
      if (prevFocus?.isConnected) prevFocus.focus({ preventScroll: true });
    }
    return ok;
  };
  const findCopyTip = (btn) => {
    if (!btn) return null;
    const inActions = btn.closest(".copy-actions")?.querySelector(".copy-tip");
    if (inActions) return inActions;
    if (btn.nextElementSibling?.classList?.contains("copy-tip")) return btn.nextElementSibling;
    if (btn.previousElementSibling?.classList?.contains("copy-tip")) return btn.previousElementSibling;
    return btn.closest(".copy-box, .quickstart-box, .copy-wrap")?.querySelector(".copy-tip") || null;
  };
  const setCopyBtnLabel = (btn, text) => {
    const labelEl = btn.querySelector(".copy-btn-label");
    if (labelEl) labelEl.textContent = text;
    else if (!btn.querySelector("svg, .icon-copy, .icon-check")) btn.textContent = text;
  };
  const resetCopyState = (btn, tip = findCopyTip(btn)) => {
    if (!btn) return;
    window.clearTimeout(copyTimers.get(btn));
    delete btn.dataset.copied;
    delete btn.dataset.failed;
    if (btn.dataset.copyLabel) setCopyBtnLabel(btn, btn.dataset.copyLabel);
    if (tip) { tip.textContent = ""; delete tip.dataset.failed; }
  };
  const applyCopyResult = (btn, tip, ok) => {
    window.clearTimeout(copyTimers.get(btn));
    if (ok) {
      delete btn.dataset.failed;
      btn.dataset.copied = "true";
      setCopyBtnLabel(btn, "Copied");
      if (tip) {
        delete tip.dataset.failed;
        const msg = lastCopyMsg === "Copied" ? "Copied\u00A0" : "Copied";
        lastCopyMsg = msg;
        tip.textContent = msg;
      }
    } else {
      delete btn.dataset.copied;
      btn.dataset.failed = "true";
      setCopyBtnLabel(btn, "Failed");
      if (tip) {
        tip.dataset.failed = "true";
        lastCopyMsg = "Copy failed";
        tip.textContent = lastCopyMsg;
      }
    }
    copyTimers.set(btn, window.setTimeout(() => resetCopyState(btn, tip), 1800));
  };
  const handleCopyClick = (btn) => {
    const target = document.getElementById(btn.getAttribute("data-copy-target") || "");
    const text = target ? String(target.value !== undefined ? target.value : target.textContent || "").trim() : "";
    if (!text) return;
    const labelEl = btn.querySelector(".copy-btn-label");
    const tip = findCopyTip(btn);
    if (!btn.dataset.copyLabel) btn.dataset.copyLabel = (labelEl ? labelEl.textContent : btn.textContent).trim() || "Copy";
    copyText(text).then((ok) => applyCopyResult(btn, tip, Boolean(ok)))
      .catch(() => applyCopyResult(btn, tip, false));
  };
  document.addEventListener("click", (ev) => {
    const btn = ev.target.closest?.(".oaw-copy-btn[data-copy-target], .copy-btn[data-copy-target]");
    if (btn) handleCopyClick(btn);
  });

  const QUICKSTART_DEFAULTS = {
    captionSetup: "Paste into Gemini chat once — creates your private sheet without deleting mail or labeling unfamiliar senders.",
    captionSchedule: "Paste into Gemini chat to set up both recurring Scheduled Actions using Google Workspace.",
  };
  const setQuickstartMode = (box, mode) => {
    if (!box) return;
    const nextMode = mode === "schedule" ? "schedule" : "setup";
    box.querySelectorAll(".quickstart-panel[data-quickstart-panel]").forEach((panel) => {
      const match = panel.getAttribute("data-quickstart-panel") === nextMode;
      panel.hidden = match ? false : "until-found";
    });
    box.setAttribute("data-mode", nextMode);
    box.querySelectorAll(".quickstart-toggle-btn[data-quickstart-mode]").forEach((b) => {
      b.setAttribute("aria-pressed", String(b.getAttribute("data-quickstart-mode") === nextMode));
    });
    const caption = box.querySelector(".quickstart-caption, #quickstart-caption");
    if (caption) {
      const capAttr = nextMode === "schedule" ? "data-caption-schedule" : "data-caption-setup";
      const capDefault = nextMode === "schedule" ? QUICKSTART_DEFAULTS.captionSchedule : QUICKSTART_DEFAULTS.captionSetup;
      caption.textContent = box.getAttribute(capAttr) || caption.getAttribute(capAttr) || capDefault;
    }
    box.querySelectorAll(".copy-btn, .oaw-copy-btn").forEach((btn) => resetCopyState(btn));
  };
  document.addEventListener("click", (ev) => {
    const toggle = ev.target.closest?.(".quickstart-toggle-btn[data-quickstart-mode]");
    const box = toggle?.closest(".quickstart-box");
    if (toggle && box) setQuickstartMode(box, toggle.getAttribute("data-quickstart-mode"));
  });
  document.addEventListener("beforematch", (ev) => {
    const target = ev.target instanceof Element ? ev.target : null;
    const panel = target?.closest?.(".quickstart-panel[data-quickstart-panel]");
    const box = panel?.closest?.(".quickstart-box");
    const mode = panel?.getAttribute("data-quickstart-panel");
    if (box && mode) setQuickstartMode(box, mode);
  });

  const highlightTimers = new WeakMap();
  const handlePillScroll = (pill, ev) => {
    const targetId = pill.getAttribute("data-scroll-target");
    const target = targetId ? document.getElementById(targetId) : null;
    if (!target) return;
    ev.preventDefault();
    const scope = pill.parentElement || document;
    scope.querySelectorAll(".hero-cmd-pill[data-scroll-target]").forEach((p) => {
      const selected = p === pill;
      p.classList.toggle("is-selected", selected);
      p.setAttribute("aria-pressed", String(selected));
    });
    const reduced = window.matchMedia?.("(prefers-reduced-motion: reduce)").matches;
    target.scrollIntoView({ behavior: reduced ? "auto" : "smooth", block: "center" });
    if (!target.hasAttribute("tabindex")) target.setAttribute("tabindex", "-1");
    target.focus({ preventScroll: true });
    window.clearTimeout(highlightTimers.get(target));
    target.classList.add("is-highlighted");
    highlightTimers.set(target, window.setTimeout(() => target.classList.remove("is-highlighted"), 1800));
  };
  document.addEventListener("click", (ev) => {
    const pill = ev.target.closest?.(".hero-cmd-pill[data-scroll-target]");
    if (pill) handlePillScroll(pill, ev);
  });

  const DEMO_THEME_LABELS = { white: "Pure White", paper: "Warm Paper", dark: "Dark", "dark-paper": "Dark Paper" };
  const syncDemoThemeLabel = (theme) => {
    const label = document.getElementById("demoThemeLabel");
    if (label && theme) {
      label.textContent = Object.prototype.hasOwnProperty.call(DEMO_THEME_LABELS, theme) ? DEMO_THEME_LABELS[theme] : theme;
    }
  };
  syncDemoThemeLabel(root.getAttribute("data-theme") || "white");
  window.addEventListener("oaw:theme-change", (ev) => syncDemoThemeLabel(ev.detail?.theme || root.getAttribute("data-theme")));

  const frame = document.getElementById("reportFrame"), empty = document.getElementById("reportEmptyState");
  if (frame || empty) {
    const setEmpty = (show) => {
      if (empty) { empty.hidden = !show; empty.classList.toggle("is-visible", show); empty.toggleAttribute("data-empty", show); empty.setAttribute("aria-hidden", String(!show)); }
      if (frame) { frame.hidden = show; frame.setAttribute("aria-hidden", String(show)); }
    };
    if (params.get("empty") === "1" || !frame || !(frame.getAttribute("src") || "").trim()) {
      if (frame && params.get("empty") === "1") frame.removeAttribute("src");
      setEmpty(true);
    } else {
      setEmpty(false);
      frame.addEventListener("error", () => setEmpty(true));
      frame.addEventListener("load", () => {
        try {
          const doc = frame.contentDocument;
          if (doc && (!doc.body || (!doc.body.childElementCount && !doc.body.textContent.trim()))) setEmpty(true);
        } catch { /* cross-origin loaded */ }
      });
    }
  }
})();
