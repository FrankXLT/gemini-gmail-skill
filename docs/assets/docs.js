/* SPDX-License-Identifier: MIT */
/* Documentation Hub — Chapter Filter, Deep-Link Unfilter, Scrollspy & Mobile Chapters Dialog */
"use strict";

(() => {
  const searchInput = document.getElementById("docsSearchInput");
  const chapters = Array.from(document.querySelectorAll(".doc-chapter"));
  if (!searchInput || !chapters.length) return;

  const statusEl = document.getElementById("docsSearchStatus");
  const clearBtn = document.getElementById("docsSearchClearBtn");
  const resetBtn = document.getElementById("docsResetSearchBtn");
  const emptyState = document.getElementById("docsEmptyState");
  const emptyQuery = document.getElementById("docsEmptyQuery");
  const railLinks = Array.from(document.querySelectorAll(".docs-rail-link"));
  const modalLinks = Array.from(document.querySelectorAll("#docsTocDialog .docs-rail-link, .docs-toc-modal-list a"));
  const allTocLinks = Array.from(new Set([...railLinks, ...modalLinks]));
  const crumbEl = document.getElementById("docsCurrentChapterTitle");
  const tocDialog = document.getElementById("docsTocDialog");
  const tocToggle = document.getElementById("docsTocToggle");

  const reducedMotion = () => typeof window.matchMedia === "function" && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  const decodeHashId = (raw) => {
    if (!raw || !raw.startsWith("#") || raw.length < 2) return "";
    try { return decodeURIComponent(raw.slice(1)); } catch { return ""; }
  };
  const hashIdOf = (el) => decodeHashId(el?.getAttribute("href") || "");
  const chapterForHash = (id) => {
    const target = id ? document.getElementById(id) : null;
    return !target ? null : target.classList.contains("doc-chapter") ? target : target.closest(".doc-chapter");
  };
  const chapterLabel = (ch) => {
    if (!ch) return "";
    const link = railLinks.find((a) => hashIdOf(a) === ch.id);
    const labelNode = link?.querySelector(".docs-toc-label") || ch.querySelector(".docs-chapter-title");
    return (labelNode?.textContent || link?.textContent || ch.id).trim();
  };
  const updateCrumb = (ch) => {
    if (!crumbEl || !ch?.id) return;
    const label = chapterLabel(ch);
    if (label) crumbEl.textContent = label;
    if (crumbEl.tagName === "A") crumbEl.setAttribute("href", `#${ch.id}`);
  };

  const syncTocLinks = (targetId) => {
    allTocLinks.forEach((link) => {
      const match = Boolean(targetId) && hashIdOf(link) === targetId;
      if (match) link.setAttribute("aria-current", "true");
      else link.removeAttribute("aria-current");
      link.classList.toggle("target-current", match);
    });
  };
  const setActiveByChapterId = (id) => {
    const ch = chapters.find((n) => n.id === id && !n.hidden) || chapters.find((n) => !n.hidden);
    if (!ch) { syncTocLinks(""); return; }
    syncTocLinks(ch.id);
    updateCrumb(ch);
  };
  const findVisibleChapterId = () => {
    const visible = chapters.filter((ch) => !ch.hidden);
    if (!visible.length) return "";
    if (window.scrollY <= 4) return visible[0].id;
    const maxScroll = document.documentElement.scrollHeight - window.innerHeight;
    if (maxScroll > 0 && window.scrollY >= maxScroll - 4) return visible[visible.length - 1].id;
    let active = visible[0];
    for (const ch of visible) {
      if (ch.getBoundingClientRect().top <= 140) active = ch;
      else break;
    }
    return active.id;
  };

  const getHaystack = (ch) => {
    const heading = ch.querySelector(".docs-chapter-title")?.textContent || "";
    const kw = ch.getAttribute("data-keywords") || "";
    return `${kw} ${heading} ${ch.textContent || ""}`.toLowerCase();
  };
  const applyFilter = () => {
    const raw = searchInput.value.trim();
    const terms = raw ? raw.toLowerCase().split(/\s+/).filter(Boolean) : [];
    const hasQuery = terms.length > 0;
    const visibleIds = new Set();
    let matchedCount = 0;

    chapters.forEach((ch) => {
      const hay = hasQuery ? getHaystack(ch) : "";
      const matched = !hasQuery || terms.every((t) => hay.includes(t));
      ch.hidden = !matched;
      if (hasQuery && matched) ch.setAttribute("data-search-match", "true");
      else ch.removeAttribute("data-search-match");
      if (matched) { matchedCount += 1; if (ch.id) visibleIds.add(ch.id); }
    });
    allTocLinks.forEach((link) => {
      const owner = chapterForHash(hashIdOf(link));
      link.classList.toggle("is-dimmed", Boolean(owner && !visibleIds.has(owner.id)));
    });

    if (statusEl) {
      statusEl.textContent = !hasQuery ? `${chapters.length} chapters` : matchedCount === 0 ? "0 matches" : `${matchedCount} of ${chapters.length} chapters`;
    }
    if (clearBtn) { clearBtn.hidden = !hasQuery; clearBtn.disabled = !hasQuery; }
    if (emptyState) emptyState.hidden = matchedCount > 0;
    if (emptyQuery) emptyQuery.textContent = raw;
  };
  const clearFilter = (focusInput = true) => {
    searchInput.value = "";
    applyFilter();
    if (focusInput) searchInput.focus();
  };

  const revealTarget = (rawHash, shouldScroll = false, shouldFocus = false) => {
    const id = decodeHashId(rawHash);
    const target = id ? document.getElementById(id) : null;
    if (!target) return null;
    const owner = target.classList.contains("doc-chapter") ? target : target.closest(".doc-chapter");
    const wasHidden = Boolean(owner && owner.hidden);
    if (wasHidden) clearFilter(false);
    if (owner) setActiveByChapterId(owner.id);
    const focusTarget = () => {
      if (!shouldFocus) return;
      if (!target.hasAttribute("tabindex")) target.setAttribute("tabindex", "-1");
      target.focus({ preventScroll: true });
    };
    if (shouldScroll) {
      const scrollAndFocus = () => {
        target.scrollIntoView({ behavior: reducedMotion() ? "auto" : "smooth", block: "start" });
        focusTarget();
      };
      if (wasHidden) window.requestAnimationFrame(scrollAndFocus);
      else scrollAndFocus();
    } else {
      focusTarget();
    }
    return target;
  };

  const bindShortcuts = () => {
    searchInput.addEventListener("input", applyFilter);
    searchInput.addEventListener("keydown", (ev) => {
      if (ev.key === "Escape" && searchInput.value) { ev.preventDefault(); clearFilter(true); }
    });
    clearBtn?.addEventListener("click", () => clearFilter(true));
    resetBtn?.addEventListener("click", () => clearFilter(true));
    document.addEventListener("keydown", (ev) => {
      if (ev.defaultPrevented || ev.isComposing) return;
      if (ev.key !== "/" || ev.ctrlKey || ev.metaKey || ev.altKey) return;
      if (document.querySelector("dialog[open]")) return;
      const el = document.activeElement;
      const tag = el?.tagName?.toUpperCase() || "";
      if (tag === "INPUT" || tag === "TEXTAREA" || tag === "SELECT" || el?.isContentEditable) return;
      ev.preventDefault();
      searchInput.focus();
    });
  };

  const attachDialogBackdropGuard = (dialog) => {
    if (typeof HTMLDialogElement !== "undefined" && "closedBy" in HTMLDialogElement.prototype) return;
    const outsideRect = (ev) => {
      const r = dialog.getBoundingClientRect();
      return ev.clientX < r.left || ev.clientX > r.right || ev.clientY < r.top || ev.clientY > r.bottom;
    };
    let pressedOut = false;
    let sawPointer = false;
    dialog.addEventListener("pointerdown", (ev) => {
      if (ev.pointerType === "mouse" && ev.button !== 0) return;
      sawPointer = true;
      pressedOut = ev.target === dialog && outsideRect(ev);
    });
    dialog.addEventListener("pointerup", (ev) => {
      if (ev.pointerType === "mouse" && ev.button !== 0) return;
      if (pressedOut && outsideRect(ev) && dialog.open) dialog.close();
      pressedOut = false;
      window.requestAnimationFrame(() => { sawPointer = false; });
    });
    dialog.addEventListener("pointercancel", () => { pressedOut = false; sawPointer = false; });
    dialog.addEventListener("click", (ev) => {
      if (!sawPointer && ev.target === dialog && outsideRect(ev) && dialog.open) dialog.close();
    });
  };

  const bindTocDialog = () => {
    if (!tocDialog || !tocToggle) return;
    let closedByNav = false;
    attachDialogBackdropGuard(tocDialog);
    tocToggle.addEventListener("click", () => {
      if (typeof tocDialog.showModal === "function" && !tocDialog.open) {
        closedByNav = false;
        tocDialog.showModal();
        tocToggle.setAttribute("aria-expanded", "true");
      }
    });
    tocDialog.querySelectorAll("[data-close-dialog]").forEach((btn) => {
      btn.addEventListener("click", () => { if (tocDialog.open) tocDialog.close(); });
    });
    tocDialog.addEventListener("click", (ev) => {
      const link = ev.target.closest?.('a[href^="#"]');
      if (!link) return;
      if (ev.metaKey || ev.ctrlKey || ev.shiftKey || ev.altKey || ev.button !== 0) return;
      const href = link.getAttribute("href") || "";
      ev.preventDefault();
      if (href) { try { window.history.replaceState(null, "", href); } catch { /* noop */ } }
      closedByNav = true;
      if (tocDialog.open) tocDialog.close();
      window.requestAnimationFrame(() => revealTarget(href, true, true));
    });
    tocDialog.addEventListener("close", () => {
      tocToggle.setAttribute("aria-expanded", "false");
      if (!closedByNav) tocToggle.focus();
      closedByNav = false;
    });
  };

  const bindScrollspy = () => {
    let spyRaf = 0;
    const scheduleSpy = () => {
      if (spyRaf) return;
      spyRaf = window.requestAnimationFrame(() => {
        spyRaf = 0;
        const activeId = findVisibleChapterId();
        if (activeId) setActiveByChapterId(activeId);
        else syncTocLinks("");
      });
    };
    window.addEventListener("scroll", scheduleSpy, { passive: true });
    window.addEventListener("resize", scheduleSpy, { passive: true });
  };

  document.addEventListener("click", (ev) => {
    if (ev.defaultPrevented) return;
    const link = ev.target.closest?.(".docs-rail-link, .docs-empty-jump, .docs-toc-modal-list a, .docs-subbar-crumb");
    if (!link || link.closest("#docsTocDialog")) return;
    const href = link.getAttribute("href") || "";
    if (href.startsWith("#")) revealTarget(href, false);
  });
  window.addEventListener("hashchange", () => revealTarget(window.location.hash, false));

  bindShortcuts();
  bindTocDialog();
  applyFilter();
  if (window.location.hash && revealTarget(window.location.hash, false)) {
    bindScrollspy();
    return;
  }
  const initialId = findVisibleChapterId() || chapters[0].id;
  setActiveByChapterId(initialId);
  bindScrollspy();
})();
