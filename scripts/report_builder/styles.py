# SPDX-License-Identifier: MIT
"""Quiet UI CSS stylesheet (Hybrid v3.5.1) for standalone Gmail weekly reports.

Zero external CDNs or fonts, responsive across 390px/860px/1440px, and strict
html.no-js parity so CSS radio rules never fight JS state management.
"""

from __future__ import annotations

REPORT_CSS: str = """\
:root {
  --bg: #ffffff;
  --surface: #fafafa;
  --ink: #111827;
  --ink-2: #374151;
  --ink-muted: #6b7280;
  --ink-faint: #9ca3af;
  --rule: #e5e7eb;
  --rule-soft: #f3f4f6;
  --cat: #334155;
  --uncat: #d97706;
  --sans: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
  --mono: ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, monospace;
}

*, *::before, *::after { box-sizing: border-box; }
[hidden] { display: none !important; }
html, body { margin: 0; padding: 0; background: var(--bg); color: var(--ink); font-family: var(--sans); font-size: 13.5px; line-height: 1.5; -webkit-font-smoothing: antialiased; overflow-x: hidden; }
.nx-wrap { max-width: 1120px; margin: 0 auto; padding: 24px 20px 56px; }

/* Visually hidden radios keeping keyboard Tab & arrow navigation intact */
.nx-radio { position: absolute; width: 1px; height: 1px; margin: -1px; padding: 0; border: 0; overflow: hidden; clip: rect(0 0 0 0); clip-path: inset(50%); white-space: nowrap; }

/* Clear :focus-visible rings across interactive controls and radio-linked tab pills */
button:focus-visible, a:focus-visible, select:focus-visible, [tabindex]:focus-visible,
.nx-tab-pill:focus-visible, .nx-hz-btn:focus-visible, .nx-leg-pill:focus-visible, .nx-dec-btn:focus-visible {
  outline: 2px solid var(--ink);
  outline-offset: 2px;
}
#nx-tab-all:focus-visible ~ * label[for="nx-tab-all"],
#nx-tab-promotions:focus-visible ~ * label[for="nx-tab-promotions"],
#nx-tab-updates:focus-visible ~ * label[for="nx-tab-updates"],
#nx-tab-social:focus-visible ~ * label[for="nx-tab-social"],
#nx-tab-forums:focus-visible ~ * label[for="nx-tab-forums"],
#nx-tab-primary:focus-visible ~ * label[for="nx-tab-primary"] {
  outline: 2px solid var(--ink);
  outline-offset: 2px;
}

/* 1. Single-source calm header */
.nx-header { display: flex; flex-wrap: wrap; align-items: baseline; justify-content: space-between; gap: 6px 20px; padding-bottom: 12px; border-bottom: 1px solid var(--rule); }
.nx-title-group { display: flex; flex-wrap: wrap; align-items: baseline; gap: 4px 14px; min-width: 0; }
.nx-title { margin: 0; font-size: 18px; font-weight: 600; letter-spacing: -0.015em; color: var(--ink); }
.nx-subtitle { margin: 0; font-size: 12.5px; color: var(--ink-muted); font-variant-numeric: tabular-nums; }

/* 2. Single-row toolbar: rounded tab pills + horizon switch */
.nx-toolbar { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 10px 16px; padding: 12px 0 10px; }
.nx-tab-pills { display: flex; flex-wrap: wrap; align-items: center; gap: 6px; min-width: 0; }
.nx-tab-pill { display: inline-flex; align-items: center; gap: 4px; min-height: 28px; padding: 4px 11px; border: 1px solid var(--rule); border-radius: 999px; background: var(--bg); color: var(--ink-2); font-family: inherit; font-size: 12px; font-weight: 500; line-height: 1.2; cursor: pointer; white-space: nowrap; user-select: none; transition: background 0.14s ease, border-color 0.14s ease, color 0.14s ease; }
.nx-tab-pill:hover { border-color: var(--ink-faint); color: var(--ink); }
.nx-tab-pill.is-active, .nx-tab-pill[aria-pressed="true"] { background: var(--ink); border-color: var(--ink); color: #ffffff; }
.nx-tab-count { font-size: 11px; color: var(--ink-muted); font-variant-numeric: tabular-nums; font-weight: 400; }
.nx-tab-pill.is-active .nx-tab-count, .nx-tab-pill[aria-pressed="true"] .nx-tab-count { color: rgba(255, 255, 255, 0.85); }

.nx-horizon-switch { display: inline-flex; align-items: center; gap: 4px; font-size: 12px; color: var(--ink-muted); flex-shrink: 0; }
.nx-horizon-label { font-size: 11.5px; color: var(--ink-muted); margin-right: 4px; }
.nx-hz-btn { display: inline-flex; align-items: center; justify-content: center; min-height: 28px; min-width: 34px; padding: 3px 9px; border: 1px solid var(--rule); border-radius: 999px; background: var(--bg); color: var(--ink-2); font-family: inherit; font-size: 11.5px; font-weight: 500; cursor: pointer; font-variant-numeric: tabular-nums; transition: background 0.14s ease, border-color 0.14s ease, color 0.14s ease; }
.nx-hz-btn:hover { border-color: var(--ink-faint); color: var(--ink); }
.nx-hz-btn[aria-pressed="true"] { background: var(--ink); border-color: var(--ink); color: #ffffff; font-weight: 600; }

/* 3. Single-row Gmail query line */
.nx-query-line { display: flex; align-items: center; gap: 8px; min-height: 38px; padding: 6px 10px; margin-bottom: 16px; border: 1px solid var(--rule); border-radius: 6px; background: var(--surface); }
.nx-query-label { font-size: 10px; font-weight: 600; letter-spacing: 0.06em; text-transform: uppercase; color: var(--ink-muted); white-space: nowrap; flex-shrink: 0; }
.nx-query-line code, .nx-query-code { flex: 1 1 auto; min-width: 0; padding: 2px 4px; font-family: var(--mono); font-size: 11.5px; color: var(--ink); white-space: nowrap; overflow-x: auto; scrollbar-width: thin; }
.nx-query-actions { display: inline-flex; align-items: center; gap: 6px; flex-shrink: 0; }
.nx-btn, .nx-reset-btn, .nx-copy-btn, .nx-open-gmail { display: inline-flex; align-items: center; justify-content: center; gap: 4px; min-height: 26px; padding: 3px 9px; border: 1px solid var(--rule); border-radius: 5px; background: var(--bg); color: var(--ink-2); font-family: inherit; font-size: 11.5px; font-weight: 500; line-height: 1.2; text-decoration: none; white-space: nowrap; cursor: pointer; transition: border-color 0.14s ease, background 0.14s ease, color 0.14s ease; }
.nx-btn:hover, .nx-reset-btn:hover, .nx-copy-btn:hover, .nx-open-gmail:hover { border-color: var(--ink-faint); color: var(--ink); background: var(--rule-soft); }
.nx-copy-tip { font-size: 11px; font-weight: 600; color: #065f46; opacity: 0; white-space: nowrap; pointer-events: none; transition: opacity 0.16s ease; }
.nx-copy-tip.is-visible, .nx-copy-tip.is-shown, .nx-copy-tip[data-visible="true"] { opacity: 1; }

/* 4. 6-card operational KPI strip */
.nx-kpi-strip { display: grid; grid-template-columns: repeat(6, minmax(0, 1fr)); gap: 10px; margin: 0 0 24px; }
.nx-kpi-card, .nx-kpi { display: flex; flex-direction: column; gap: 2px; min-width: 0; padding: 10px 12px; border: 1px solid var(--rule); border-radius: 6px; background: var(--surface); }
.nx-kpi-label { font-size: 10.5px; font-weight: 500; color: var(--ink-muted); letter-spacing: 0.02em; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.nx-kpi-val { font-size: clamp(14px, 1.25vw, 17px); font-weight: 600; line-height: 1.25; letter-spacing: -0.02em; color: var(--ink); font-variant-numeric: tabular-nums; }
.nx-kpi-sub { font-size: 11px; line-height: 1.3; color: var(--ink-muted); font-variant-numeric: tabular-nums; }
.nx-kpi-card.is-warn .nx-kpi-val, .nx-kpi.is-warn .nx-kpi-val { color: #b45309; }
.nx-kpi-card.is-ok .nx-kpi-val, .nx-kpi.is-ok .nx-kpi-val { color: #065f46; }

/* 5. Sections, time-domain blocks & unified .nx-leg-pill legend pills */
.nx-section { margin: 26px 0 0; }
.nx-sec-head { display: flex; flex-wrap: wrap; align-items: baseline; justify-content: space-between; gap: 4px 12px; margin: 0 0 10px; padding-bottom: 6px; border-bottom: 1px solid var(--rule); }
.nx-sec-title { margin: 0; font-size: 13.5px; font-weight: 600; letter-spacing: -0.01em; color: var(--ink); }
.nx-sec-sub { margin: 0; font-size: 11.5px; color: var(--ink-muted); font-variant-numeric: tabular-nums; }
.nx-td-block, .nx-panel { margin: 0 0 14px; padding: 12px 14px 10px; border: 1px solid var(--rule); border-radius: 6px; background: var(--bg); max-width: 100%; }
.nx-td-head { display: flex; flex-wrap: wrap; align-items: baseline; justify-content: space-between; gap: 4px 12px; margin-bottom: 6px; }
.nx-td-title { margin: 0; font-size: 12.5px; font-weight: 600; color: var(--ink); }
.nx-td-legend { display: flex; flex-wrap: wrap; align-items: center; gap: 5px; margin: 6px 0 8px; }
.nx-leg-pill { display: inline-flex; align-items: center; gap: 6px; min-height: 24px; padding: 3px 9px; border: 1px solid var(--rule); border-radius: 999px; background: var(--bg); color: var(--ink-2); font-family: inherit; font-size: 11.5px; line-height: 1.2; white-space: nowrap; cursor: pointer; transition: border-color 0.14s ease, background 0.14s ease, color 0.14s ease, opacity 0.14s ease; }
.nx-leg-pill:hover { border-color: var(--ink-faint); color: var(--ink); }
.nx-leg-pill[aria-pressed="true"] { border-color: var(--ink); box-shadow: 0 0 0 1px var(--ink); background: var(--surface); color: var(--ink); font-weight: 600; }
.nx-dot { display: inline-block; width: 8px; height: 8px; border-radius: 50%; flex-shrink: 0; border: 1px solid rgba(17, 24, 39, 0.18); }

.nx-td-scroll, .nx-sankey-scroll, .nx-chord-scroll { overflow-x: auto; -webkit-overflow-scrolling: touch; max-width: 100%; }
.nx-swipe-hint { display: none; margin: 0 0 4px; font-size: 10.5px; color: var(--ink-muted); }
.nx-td-seg { cursor: pointer; transition: opacity 0.14s ease; }
.nx-td-seg.is-dim, .is-dim { opacity: 0.18; }
.nx-td-seg.is-active, .is-active { opacity: 1; }
.nx-td-seg.is-active { stroke: var(--ink); stroke-width: 1; }
.nx-td-xdate { cursor: pointer; transition: fill 0.14s ease; }
.nx-td-xdate:hover { fill: var(--ink); }
.nx-td-footnote { margin: 6px 0 0; font-size: 11px; line-height: 1.4; color: var(--ink-muted); }

/* 6. Min-height readout strips (0px shift on single-line updates) */
.nx-inspect-strip { min-height: 36px; display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 6px 12px; margin-top: 8px; padding: 6px 10px; border: 1px solid var(--rule); border-radius: 6px; background: var(--surface); font-size: 12px; color: var(--ink-2); font-variant-numeric: tabular-nums; }
.nx-inspect-main { min-width: 0; overflow-wrap: anywhere; }
.nx-inspect-meta { display: inline-flex; align-items: center; gap: 8px; flex-shrink: 0; color: var(--ink-muted); font-size: 11.5px; }

/* 7. Sankey & Chord hover / highlight / dim transitions */
.nx-sk-link, .nx-sk-node, .nx-ch-arc, .nx-ch-ribbon { cursor: pointer; transition: opacity 0.16s ease, fill-opacity 0.16s ease; }
.nx-sk-rib { fill-opacity: 0.28; transition: fill-opacity 0.16s ease; }
.nx-sk-link:hover .nx-sk-rib { fill-opacity: 0.48; }
.nx-sk-link.is-hl, .nx-sk-node.is-hl, .nx-ch-arc.is-hl { opacity: 1; }
.nx-sk-link.is-hl .nx-sk-rib { fill-opacity: 0.62; }
.nx-sk-link.is-dim { opacity: 0.08; }
.nx-sk-node.is-dim, .nx-ch-arc.is-dim { opacity: 0.22; }
.nx-sk-node.is-hl .nx-sk-bar, .nx-ch-arc.is-hl .nx-ch-slice { stroke: var(--ink); stroke-width: 1.4; }
.nx-ch-ribbon { fill-opacity: 0.22; }
.nx-ch-ribbon:hover { fill-opacity: 0.44; }
.nx-ch-ribbon.is-hl { fill-opacity: 0.62; opacity: 1; }
.nx-ch-ribbon.is-dim { fill-opacity: 0.04; }
.nx-sk-link-hit, .nx-sk-node-hit, .nx-ch-arc-hit { pointer-events: all; }
.nx-sk-node text { paint-order: stroke; stroke: #ffffff; stroke-width: 3px; stroke-linejoin: round; }

/* 8. SSR pre-hydrated Steering Queue */
.nx-steer-counters { display: flex; flex-wrap: wrap; align-items: center; gap: 6px; margin-bottom: 10px; }
.nx-cnt-pill { display: inline-flex; align-items: center; gap: 5px; padding: 3px 9px; border: 1px solid var(--rule); border-radius: 999px; background: var(--surface); color: var(--ink-2); font-size: 11.5px; font-weight: 500; font-variant-numeric: tabular-nums; }
.nx-cnt-pill.is-approve { background: #ecfdf5; border-color: #a7f3d0; color: #065f46; }
.nx-cnt-pill.is-move { background: #f3f4f6; border-color: #d1d5db; color: #374151; }
.nx-cnt-pill.is-hold { background: #eff6ff; border-color: #bfdbfe; color: #1e40af; }
.nx-cnt-pill.is-pending { background: #fffbeb; border-color: #fde68a; color: #92400e; }

.nx-steer-table { width: 100%; border-collapse: collapse; border: 1px solid var(--rule); border-radius: 6px; background: var(--bg); }
.nx-steer-item > td { padding: 0; border-bottom: 1px solid var(--rule); vertical-align: top; }
.nx-steer-item:last-child > td { border-bottom: 0; }
.nx-steer-subtable { width: 100%; border-collapse: collapse; }
.nx-steer-subtable td { padding: 7px 12px; border-bottom: 1px solid var(--rule-soft); vertical-align: middle; }
.nx-steer-subtable tr:last-child td { border-bottom: 0; }

.nx-sender-row { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 4px 12px; }
.nx-sender-name { font-weight: 600; color: var(--ink); }
.nx-sender-domain { font-family: var(--mono); font-size: 11.5px; color: var(--ink-muted); }
.nx-sender-vol { font-size: 11.5px; color: var(--ink-2); font-variant-numeric: tabular-nums; }
.nx-lbl-row { display: flex; flex-wrap: wrap; align-items: center; gap: 5px 8px; }
.nx-lbl-pill { display: inline-flex; align-items: center; gap: 5px; padding: 2px 8px; border: 1px solid var(--rule); border-radius: 999px; background: var(--surface); color: var(--ink); font-size: 11px; font-weight: 500; }
.nx-tab-tag { display: inline-flex; align-items: center; padding: 1px 6px; border-radius: 4px; background: var(--rule-soft); color: var(--ink-2); font-size: 10.5px; font-weight: 500; }
.nx-steer-note { margin: 4px 0 0; font-size: 12px; color: var(--ink-2); line-height: 1.45; }

.nx-dec-group { display: flex; flex-wrap: wrap; align-items: center; gap: 6px; }
.nx-dec-btn { display: inline-flex; align-items: center; justify-content: center; min-height: 28px; padding: 4px 10px; border: 1px solid transparent; border-radius: 5px; font-family: inherit; font-size: 12px; font-weight: 500; line-height: 1.2; cursor: pointer; transition: background 0.14s ease, border-color 0.14s ease, color 0.14s ease; }
.nx-dec-btn.is-approve, .nx-dec-btn[data-action="approve"] { background: #ecfdf5; color: #065f46; border-color: #a7f3d0; }
.nx-dec-btn.is-approve[aria-pressed="true"], .nx-dec-btn[data-action="approve"][aria-pressed="true"] { background: #059669; color: #ffffff; border-color: #047857; font-weight: 600; }
.nx-dec-btn.is-move, .nx-dec-btn[data-action="move"] { background: #f3f4f6; color: #374151; border-color: #d1d5db; }
.nx-dec-btn.is-move[aria-pressed="true"], .nx-dec-btn[data-action="move"][aria-pressed="true"] { background: #475569; color: #ffffff; border-color: #334155; font-weight: 600; }
.nx-dec-btn.is-hold, .nx-dec-btn[data-action="hold"] { background: #eff6ff; color: #1e40af; border-color: #bfdbfe; }
.nx-dec-btn.is-hold[aria-pressed="true"], .nx-dec-btn[data-action="hold"][aria-pressed="true"] { background: #2563eb; color: #ffffff; border-color: #1d4ed8; font-weight: 600; }
.nx-move-select { min-height: 28px; max-width: 100%; padding: 3px 8px; border: 1px solid #d1d5db; border-radius: 5px; background: var(--bg); color: var(--ink); font-family: inherit; font-size: 12px; }

.nx-reply-bar { display: flex; flex-wrap: wrap; align-items: center; gap: 8px 12px; margin-top: 10px; padding: 10px 12px; border: 1px solid var(--rule); border-radius: 6px; background: var(--surface); }
.nx-reply-preview { flex: 1 1 240px; min-width: 0; padding: 6px 8px; border: 1px solid var(--rule); border-radius: 5px; background: var(--bg); color: var(--ink); font-family: var(--mono); font-size: 11.5px; line-height: 1.4; white-space: pre-wrap; word-break: break-word; }
.nx-reply-actions { display: inline-flex; flex-wrap: wrap; align-items: center; gap: 6px; flex-shrink: 0; }
.nx-cleaned-strip { display: flex; flex-wrap: wrap; align-items: center; gap: 6px 10px; margin-top: 10px; padding: 8px 12px; border: 1px solid var(--rule); border-radius: 6px; background: var(--surface); font-size: 11.5px; color: var(--ink-2); }
.nx-footer { margin-top: 32px; padding-top: 12px; border-top: 1px solid var(--rule); font-size: 11px; color: var(--ink-muted); display: flex; flex-wrap: wrap; justify-content: space-between; gap: 6px 16px; }

/* 9. Strict JS vs html.no-js parity (zero CSS-vs-JS selector fighting) */
html.js [data-tab-pane] { display: none; }
html.js [data-tab-pane].is-active { display: inline; }
html.js div[data-tab-pane].is-active, html.js section[data-tab-pane].is-active { display: block; }

html.no-js [data-tab-pane] { display: none; }
html.no-js #nx-tab-all:checked ~ [data-tab-pane="ALL"],
html.no-js #nx-tab-all:checked ~ * [data-tab-pane="ALL"],
html.no-js #nx-tab-promotions:checked ~ [data-tab-pane="Promotions"],
html.no-js #nx-tab-promotions:checked ~ * [data-tab-pane="Promotions"],
html.no-js #nx-tab-updates:checked ~ [data-tab-pane="Updates"],
html.no-js #nx-tab-updates:checked ~ * [data-tab-pane="Updates"],
html.no-js #nx-tab-social:checked ~ [data-tab-pane="Social"],
html.no-js #nx-tab-social:checked ~ * [data-tab-pane="Social"],
html.no-js #nx-tab-forums:checked ~ [data-tab-pane="Forums"],
html.no-js #nx-tab-forums:checked ~ * [data-tab-pane="Forums"],
html.no-js #nx-tab-primary:checked ~ [data-tab-pane="Primary"],
html.no-js #nx-tab-primary:checked ~ * [data-tab-pane="Primary"] { display: inline; }

html.no-js #nx-tab-all:checked ~ * div[data-tab-pane="ALL"],
html.no-js #nx-tab-all:checked ~ * section[data-tab-pane="ALL"],
html.no-js #nx-tab-promotions:checked ~ * div[data-tab-pane="Promotions"],
html.no-js #nx-tab-promotions:checked ~ * section[data-tab-pane="Promotions"],
html.no-js #nx-tab-updates:checked ~ * div[data-tab-pane="Updates"],
html.no-js #nx-tab-updates:checked ~ * section[data-tab-pane="Updates"],
html.no-js #nx-tab-social:checked ~ * div[data-tab-pane="Social"],
html.no-js #nx-tab-social:checked ~ * section[data-tab-pane="Social"],
html.no-js #nx-tab-forums:checked ~ * div[data-tab-pane="Forums"],
html.no-js #nx-tab-forums:checked ~ * section[data-tab-pane="Forums"],
html.no-js #nx-tab-primary:checked ~ * div[data-tab-pane="Primary"],
html.no-js #nx-tab-primary:checked ~ * section[data-tab-pane="Primary"] { display: block; }

html.no-js #nx-tab-all:checked ~ * label[for="nx-tab-all"],
html.no-js #nx-tab-promotions:checked ~ * label[for="nx-tab-promotions"],
html.no-js #nx-tab-updates:checked ~ * label[for="nx-tab-updates"],
html.no-js #nx-tab-social:checked ~ * label[for="nx-tab-social"],
html.no-js #nx-tab-forums:checked ~ * label[for="nx-tab-forums"],
html.no-js #nx-tab-primary:checked ~ * label[for="nx-tab-primary"] { background: var(--ink); border-color: var(--ink); color: #ffffff; }

html.no-js #nx-tab-all:checked ~ * label[for="nx-tab-all"] .nx-tab-count,
html.no-js #nx-tab-promotions:checked ~ * label[for="nx-tab-promotions"] .nx-tab-count,
html.no-js #nx-tab-updates:checked ~ * label[for="nx-tab-updates"] .nx-tab-count,
html.no-js #nx-tab-social:checked ~ * label[for="nx-tab-social"] .nx-tab-count,
html.no-js #nx-tab-forums:checked ~ * label[for="nx-tab-forums"] .nx-tab-count,
html.no-js #nx-tab-primary:checked ~ * label[for="nx-tab-primary"] .nx-tab-count { color: rgba(255, 255, 255, 0.85); }

/* 10. Responsive breakpoints (1440px / 860px / 390px) & print */
@media (max-width: 960px) {
  .nx-kpi-strip { grid-template-columns: repeat(3, minmax(0, 1fr)); }
}

@media (max-width: 720px) {
  .nx-swipe-hint { display: block; }
  .nx-query-line { flex-wrap: wrap; gap: 6px 8px; }
  .nx-query-line code, .nx-query-code { order: 3; flex: 1 1 100%; padding: 3px 0 1px; }
  .nx-query-actions { margin-left: auto; }
}

@media (max-width: 560px) {
  .nx-wrap { padding: 16px 12px 40px; }
  .nx-title { font-size: 16px; }
  .nx-kpi-strip { grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 8px; }
  .nx-kpi-val { font-size: 14.5px; }
  .nx-td-block, .nx-panel { padding: 10px 10px; }
  .nx-steer-subtable td { padding: 7px 9px; }
  .nx-dec-btn { min-height: 30px; padding: 5px 10px; }
}

@media (max-width: 380px) {
  .nx-kpi-val { white-space: normal; }
}

@media print {
  .nx-wrap { max-width: none; padding: 0; }
  .nx-toolbar, .nx-query-actions, .nx-swipe-hint, .nx-reply-actions, .nx-dec-group { display: none; }
  .nx-td-block, .nx-panel, .nx-steer-item { break-inside: avoid; }
  .nx-td-scroll, .nx-sankey-scroll, .nx-chord-scroll { overflow: visible; }
}
"""
