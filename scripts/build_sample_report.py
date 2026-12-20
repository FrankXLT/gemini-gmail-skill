#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Deterministic SSR HTML builder for the Hybrid v3.5.1 Quiet UI sample report."""

from __future__ import annotations

import argparse
import html
import json
import re
import sys
from pathlib import Path
from typing import Any
from urllib.parse import quote

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent))

from report_builder.charts_svg import (
    render_chord_svg,
    render_sankey_svg,
    render_time_chart_svg,
)
from report_builder.client_js import REPORT_JS
from report_builder.styles import REPORT_CSS

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DATA = REPO_ROOT / "release/examples/sample-data.json"
DEFAULT_OUT = REPO_ROOT / "release/examples/example-report-v1.0.0.html"

SCHEMA_VERSION = "3.5.1-hybrid-quiet-trifecta"
PAYLOAD_VERSION = "1.0.0"

TAB_SPECS: tuple[tuple[str, str, str], ...] = (
    ("all", "ALL", "All"),
    ("promotions", "Promotions", "Promotions"),
    ("updates", "Updates", "Updates"),
    ("social", "Social", "Social"),
    ("forums", "Forums", "Forums"),
    ("primary", "Primary", "Primary"),
)


def _esc(value: object) -> str:
    return html.escape(str(value), quote=True)


def _safe_color(val: object, fallback: str = "#64748b") -> str:
    s = str(val).strip()
    return s if re.fullmatch(r"#[0-9a-fA-F]{3,8}", s) else fallback


def _fmt_int(n: Any) -> str:
    return f"{int(n):,}"


def _slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-") or "item"


def _gmail_url(query: str) -> str:
    return "https://mail.google.com/mail/u/0/#search/" + quote(query, safe="")


def _safe_json_embed(data: dict[str, Any]) -> str:
    raw = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    return raw.replace("<", "\\u003c").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")


def validate_data(data: dict[str, Any]) -> None:
    """Validate structural and numerical invariants before rendering HTML."""
    if data.get("version") != PAYLOAD_VERSION:
        raise ValueError(f"Expected version {PAYLOAD_VERSION!r}, got {data.get('version')!r}")
    if data.get("schema_version") != SCHEMA_VERSION:
        raise ValueError(f"Expected schema_version {SCHEMA_VERSION!r}, got {data.get('schema_version')!r}")
    if len(data.get("weeks", [])) != 12:
        raise ValueError(f"Expected 12 weeks, got {len(data.get('weeks', []))}")
    tabs = data.get("tabs", [])
    vol_7d = int(data.get("kpi_posture", {}).get("volume_7d", -1))
    tab_sum = sum(int(t.get("total_7d", 0)) for t in tabs)
    if len(tabs) != 5 or tab_sum != vol_7d:
        raise ValueError(f"Tab totals sum ({tab_sum}) must equal kpi_posture.volume_7d ({vol_7d})")
    for key, expected in (("axis1_series", 6), ("domain_series", 12), ("signal_series", 10), ("steering_queue", 3)):
        if len(data.get(key, [])) != expected:
            raise ValueError(f"Expected {expected} entries in {key}, got {len(data.get(key, []))}")


def _render_header(data: dict[str, Any], default_hz: dict[str, Any]) -> str:
    meta, kpi = data["report_meta"], data["kpi_posture"]
    h1_text = str(meta["title"]).replace(" Report (Sample)", "").replace(" (Sample)", "")
    return (
        '<header class="nx-header"><div class="nx-title-group">'
        f'<h1 class="nx-title">{_esc(h1_text)}</h1><p class="nx-subtitle">'
        f'<span id="nx-range-label">{_esc(default_hz["range"])}</span> · '
        f'<span id="nx-hdr-total">{_fmt_int(kpi["volume_7d"])} threads (7d)</span> · '
        f'<span id="nx-hdr-gray">{_fmt_int(kpi["gray_zone_count"])} gray-zone</span> · '
        f'<span id="nx-hdr-queue">{_fmt_int(len(data["steering_queue"]))} steering items</span>'
        "</p></div></header>"
    )


def _render_toolbar_and_query(data: dict[str, Any], default_hz: dict[str, Any]) -> str:
    kpi = data["kpi_posture"]
    tabs_by_name = {t["tab"]: t for t in data["tabs"]}
    pills = "".join(
        f'<label class="nx-tab-pill" for="nx-tab-{tid}" data-tab="{_esc(val)}">{_esc(label)} '
        f'<span class="nx-tab-count">{_fmt_int(kpi["volume_7d"] if val == "ALL" else tabs_by_name[val]["total_7d"])}</span></label>'
        for tid, val, label in TAB_SPECS
    )
    hz_btns = "".join(
        f'<button type="button" class="nx-hz-btn" data-horizon="{_esc(hz["id"])}" '
        f'aria-pressed="{"true" if hz["id"] == default_hz["id"] else "false"}">{_esc(hz["label"])}</button>'
        for hz in data["horizons"]
    )
    q = str(default_hz["gmail_query"])
    return (
        f'<div class="nx-toolbar"><div class="nx-tab-pills" role="group" aria-label="Inbox category filter">{pills}</div>'
        f'<div class="nx-horizon-switch" role="group" aria-label="Time horizon"><span class="nx-horizon-label">Horizon</span>{hz_btns}</div></div>'
        f'<div class="nx-query-line"><span class="nx-query-label">Gmail Query</span><code id="nx-query-text">{_esc(q)}</code>'
        '<div class="nx-query-actions"><button type="button" class="nx-reset-btn" id="nx-reset-query-btn" hidden>Reset</button>'
        '<button type="button" class="nx-copy-btn" id="nx-copy-query-btn">Copy</button>'
        '<span class="nx-copy-tip" id="nx-copy-query-status" role="status" aria-live="polite"></span>'
        f'<a class="nx-open-gmail" id="nx-open-gmail-link" href="{_esc(_gmail_url(q))}" target="_blank" rel="noopener noreferrer">Open in Gmail ↗</a></div></div>'
    )


def _render_kpi_strip(data: dict[str, Any]) -> str:
    kpi = data["kpi_posture"]
    cat_sum = sum(int(t["cat_7d"]) for t in data["tabs"])
    cards = (
        ("nx-kpi-vol", "7-Day Volume", _fmt_int(kpi["volume_7d"]), "", f"{_fmt_int(cat_sum)} labeled · {_fmt_int(kpi['gray_zone_count'])} open", "nx-kpi-vol-sub"),
        ("nx-kpi-hit", "Filter Hit Rate", f"{float(kpi['filter_hit_rate_active_pct']):.1f}% → {float(kpi['filter_hit_rate_projected_pct']):.1f}%", "", "Active → projected", ""),
        ("nx-kpi-gray", "Gray-Zone Review", _fmt_int(kpi["gray_zone_count"]), " is-warn", f"{float(kpi['gray_zone_pct']):.1f}% awaiting rule", ""),
        ("nx-kpi-prot", "Protected Signals", _fmt_int(kpi["protected_signals_count"]), " is-ok", "STARRED · IMPORTANT", ""),
        ("nx-kpi-split", "Split-Tab Threads", f"{_fmt_int(kpi['split_tab_review_count'])} review · {_fmt_int(kpi['split_tab_cleaned_count'])} cleaned", "", "Cross-tab routing", ""),
        ("nx-kpi-unread", "Unread Backlog", _fmt_int(kpi["unread_backlog_14d"]), "", "14-day inbox unread", ""),
    )
    parts = "".join(
        f'<article class="nx-kpi-card{mod}"><span class="nx-kpi-label">{_esc(lbl)}</span>'
        f'<span class="nx-kpi-val" id="{vid}">{_esc(val)}</span>'
        f'<span class="nx-kpi-sub"{f" id={chr(34)}{sid}{chr(34)}" if sid else ""}>{_esc(sub)}</span></article>'
        for vid, lbl, val, mod, sub, sid in cards
    )
    return f'<section class="nx-kpi-strip" aria-label="Operational summary">{parts}</section>'


def _render_inspect_strip(prefix: str, placeholder: str) -> str:
    return (
        f'<div class="nx-inspect-strip" id="{prefix}"><span class="nx-inspect-main" id="{prefix}-text">{_esc(placeholder)}</span>'
        f'<span class="nx-inspect-meta" id="{prefix}-actions" hidden>'
        f'<a class="nx-open-gmail" id="{prefix}-gmail" href="#" target="_blank" rel="noopener noreferrer">Open in Gmail ↗</a>'
        f'<button type="button" class="nx-btn" id="{prefix}-clear">Clear</button></span></div>'
    )


def _render_time_section(data: dict[str, Any], default_hz_id: str) -> str:
    axes = ((1, "Axis 1 · Inbox Categories & Open Backlog", data["axis1_series"]), (2, "Axis 2 · Domain Labels", data["domain_series"]), (3, "Axis 3 · Purpose & Signals", data["signal_series"]))
    blocks: list[str] = []
    for axis, title, series in axes:
        pills = "".join(
            f'<button type="button" class="nx-leg-pill" data-axis="{axis}" data-series="{_esc(it["name"])}" '
            f'data-sid="{_esc(_slug(it["name"]))}" data-qterm="{_esc(it["qterm"])}" aria-pressed="false">'
            f'<span class="nx-dot" style="background:{_safe_color(it["color"])};border-color:{_safe_color(it["stroke"])}"></span>{_esc(it["name"])}</button>'
            for it in series
        )
        blocks.append(
            f'<div class="nx-td-block"><div class="nx-td-head"><h3 class="nx-td-title">{_esc(title)}</h3></div>'
            f'<div class="nx-td-legend" id="nx-td-leg-{axis}">{pills}</div>'
            '<p class="nx-swipe-hint">Swipe horizontally to inspect all weeks →</p>'
            f'<div class="nx-td-scroll">{render_time_chart_svg(data, axis, default_hz_id)}</div></div>'
        )
    footnote = str(data["report_meta"].get("axis_legend_footnote", ""))
    return (
        '<section class="nx-section" id="nx-td-container" aria-labelledby="nx-td-sec-title">'
        '<div class="nx-sec-head"><h2 class="nx-sec-title" id="nx-td-sec-title">Weekly Volume Over Time</h2>'
        '<p class="nx-sec-sub"><span id="nx-td-window-sub">12-week rolling window · Click any bar or legend pill</span></p></div>'
        + "".join(blocks) + f'<p class="nx-td-footnote">{_esc(footnote)}</p>'
        + _render_inspect_strip("nx-td-strip", "Click any weekly bar segment, date label, or legend pill to inspect Gmail queries.")
        + "</section>"
    )


def _render_flow_sections(data: dict[str, Any]) -> str:
    specs = (
        ("nx-sankey-wrap", "nx-sk-sec-title", "End-to-End Routing Flow (4-Column Sankey)", "Sender Cluster → Category → Domain → Signal (7-day volume)", "Swipe horizontally to inspect all 4 columns →", "nx-sankey-scroll", render_sankey_svg(data), "nx-flow-strip", "Click any node or flow ribbon to inspect routing volume and Gmail query."),
        ("nx-chord-wrap", "nx-ch-sec-title", "Three-Axis Intersection (Trifecta Chord)", "Category ↔ Domain ↔ Signal co-occurrence (7-day volume)", "Swipe horizontally to inspect full chord ring →", "nx-chord-scroll", render_chord_svg(data), "nx-chord-strip", "Click any sector arc or chord ribbon to inspect axis intersections."),
    )
    return "".join(
        f'<section class="nx-section" id="{sid}" aria-labelledby="{tid}">'
        f'<div class="nx-sec-head"><h2 class="nx-sec-title" id="{tid}">{_esc(title)}</h2><p class="nx-sec-sub">{_esc(sub)}</p></div>'
        f'<div class="nx-panel"><p class="nx-swipe-hint">{_esc(hint)}</p><div class="{scls}">{svg}</div>'
        f'{_render_inspect_strip(strip_id, strip_ph)}</div></section>'
        for sid, tid, title, sub, hint, scls, svg, strip_id, strip_ph in specs
    )


def _render_steering_section(data: dict[str, Any]) -> str:
    queue, domains = data["steering_queue"], [d["name"] for d in data["domain_series"]]
    rows: list[str] = []
    for item in queue:
        rank = int(item["rank"])
        tab_tags = "".join(f'<span class="nx-tab-tag">{_esc(t)}</span>' for t in item.get("tabs", []))
        sec_pills = "".join(f'<span class="nx-lbl-pill">{_esc(s)}</span>' for s in item.get("proposed_secondary", []))
        opts = "".join(f'<option value="{_esc(d)}"{" selected" if d == item["proposed_primary"] else ""}>{_esc(d)}</option>' for d in domains)
        rows.append(
            f'<tr class="nx-steer-item" data-rank="{rank}"><td>'
            '<table class="nx-steer-subtable" role="presentation"><tbody>'
            f'<tr><td><div class="nx-sender-row"><span><span class="nx-sender-name">#{rank} {_esc(item["sender"])}</span> '
            f'<span class="nx-sender-domain">{_esc(item["domain"])}</span></span>'
            f'<span><span class="nx-sender-vol">{_fmt_int(item["count"])} {_esc(item["unit"])}</span> {tab_tags}</span></div></td></tr>'
            f'<tr><td><div class="nx-lbl-row"><span class="nx-lbl-pill"><span class="nx-dot" style="background:{_safe_color(item["dot"])}"></span>{_esc(item["proposed_primary"])}</span>'
            f'{sec_pills}<a class="nx-open-gmail" href="{_esc(_gmail_url(item["gmail_query"]))}" target="_blank" rel="noopener noreferrer">Open in Gmail ↗</a>'
            f'</div><p class="nx-steer-note">{_esc(item["note"])}</p></td></tr>'
            '<tr><td><div class="nx-dec-group">'
            f'<button type="button" class="nx-dec-btn is-approve" data-rank="{rank}" data-action="approve" aria-pressed="false">Approve</button>'
            f'<button type="button" class="nx-dec-btn is-move" data-rank="{rank}" data-action="move" aria-pressed="false">Move</button>'
            f'<button type="button" class="nx-dec-btn is-hold" data-rank="{rank}" data-action="hold" aria-pressed="false">Hold</button>'
            f'<select class="nx-move-select" data-rank="{rank}" aria-label="Move destination label" hidden>{opts}</select>'
            '</div></td></tr></tbody></table></td></tr>'
        )
    cleaned = "".join(
        f'<span>{_esc(c["sender"])} (<code>{_esc(c["domain"])}</code> → {_esc(c["label"])} · {_esc(c["signal"])}) '
        f'<a class="nx-open-gmail" href="{_esc(_gmail_url(c["gmail_query"]))}" target="_blank" rel="noopener noreferrer">Open in Gmail ↗</a></span>'
        for c in data.get("split_tab_cleaned", [])
    )
    return (
        '<section class="nx-section" id="nx-steering-section" aria-labelledby="nx-steer-sec-title">'
        '<div class="nx-sec-head"><h2 class="nx-sec-title" id="nx-steer-sec-title">Steering Queue &amp; Split-Tab Hygiene</h2>'
        '<p class="nx-sec-sub">Pre-hydrated proposals · Select decisions to compose Gemini reply</p></div>'
        '<div class="nx-steer-counters" role="status" aria-live="polite">'
        '<span class="nx-cnt-pill is-approve" id="nx-cnt-approved">Approved <span id="nx-cnt-approved-n">0</span></span>'
        '<span class="nx-cnt-pill is-move" id="nx-cnt-move">Move <span id="nx-cnt-move-n">0</span></span>'
        '<span class="nx-cnt-pill is-hold" id="nx-cnt-hold">Hold <span id="nx-cnt-hold-n">0</span></span>'
        f'<span class="nx-cnt-pill is-pending" id="nx-cnt-pending">Pending <span id="nx-cnt-pending-n">{_fmt_int(len(queue))}</span></span></div>'
        f'<table class="nx-steer-table" id="nx-steer-table" role="presentation"><tbody>{"".join(rows)}</tbody></table>'
        '<div class="nx-reply-bar"><div class="nx-reply-preview" id="nx-reply-text" aria-live="polite">'
        'Select Approve, Move, or Hold above to build a copy-ready Gemini reply.</div>'
        '<div class="nx-reply-actions"><button type="button" class="nx-copy-btn" id="nx-copy-reply-btn">Copy Reply</button>'
        '<span class="nx-copy-tip" id="nx-copy-reply-status" role="status" aria-live="polite"></span>'
        '<button type="button" class="nx-reset-btn" id="nx-clear-decisions-btn">Reset</button></div></div>'
        f'<div class="nx-cleaned-strip" id="nx-cleaned-list"><strong>Cleaned split-tab:</strong> {cleaned}</div></section>'
    )


def render_report_html(data: dict[str, Any]) -> str:
    """Validate payload invariants and render the standalone Hybrid v3.5.1 HTML."""
    validate_data(data)
    meta = data["report_meta"]
    default_hz_id = str(meta.get("default_horizon", "12w"))
    hz_map = {h["id"]: h for h in data["horizons"]}
    default_hz = hz_map[default_hz_id]
    title_raw = str(meta["title"]).replace("<", "&lt;").replace(">", "&gt;")
    radios = "".join(
        f'<input class="nx-radio" type="radio" name="nx-tab" id="nx-tab-{tid}" value="{_esc(val)}"{" checked" if val == "ALL" else ""}>'
        for tid, val, _ in TAB_SPECS
    )
    footer = (
        '<footer class="nx-footer">'
        f'<span>Read-only sample report · Fictional .example data only · Schema {_esc(data["schema_version"])}</span>'
        "</footer>"
    )
    body_inner = (
        f"{radios}"
        f"{_render_header(data, default_hz)}"
        "<main>"
        f"{_render_toolbar_and_query(data, default_hz)}"
        f"{_render_kpi_strip(data)}"
        f"{_render_time_section(data, default_hz_id)}"
        f"{_render_flow_sections(data)}"
        f"{_render_steering_section(data)}"
        "</main>"
        f"{footer}"
    )
    return (
        '<!DOCTYPE html><html lang="en" class="no-js"><head>'
        '<meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        f"<title>{title_raw}</title>"
        '<link rel="icon" href="data:,">'
        f"<style>{REPORT_CSS}</style>"
        "</head><body>"
        f'<div class="nx-wrap">{body_inner}</div>'
        f'<script id="nexus-report-data" type="application/json">{_safe_json_embed(data)}</script>'
        f"<script>{REPORT_JS}</script>"
        "</body></html>\n"
    )


def main(argv: list[str] | None = None) -> int:
    """CLI entry point for building or checking the sample Hybrid HTML report."""
    parser = argparse.ArgumentParser(description="Build or verify the deterministic sample HTML report.")
    parser.add_argument("--data", type=Path, default=DEFAULT_DATA, help="Path to sample-data.json")
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT, help="Path to output HTML file")
    parser.add_argument("--check", action="store_true", help="Exit 1 if output differs from file on disk")
    args = parser.parse_args(argv)

    data = json.loads(args.data.read_text(encoding="utf-8"))
    rendered = render_report_html(data)
    if args.check:
        if not args.out.exists():
            print(f"MISSING: {args.out}", file=sys.stderr)
            return 1
        existing = args.out.read_text(encoding="utf-8")
        if existing != rendered:
            print(f"DRIFT: {args.out} differs from rendered output", file=sys.stderr)
            return 1
        print(f"OK: {args.out} matches rendered output ({len(rendered)} chars)")
        return 0

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(rendered, encoding="utf-8")
    print(f"Wrote {args.out} ({len(rendered)} chars)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
