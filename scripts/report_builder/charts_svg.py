# SPDX-License-Identifier: MIT
"""Deterministic SSR SVG renderers for the Hybrid v3.5.1 Quiet UI report.

Renders three stacked time-domain charts, a 4-column Sankey routing diagram,
and a 3-sector Trifecta radial chord diagram with all 6 tab panes pre-rendered.
"""

from __future__ import annotations

import html
import math
import re

TABS: tuple[str, ...] = ("ALL", "Promotions", "Updates", "Social", "Forums", "Primary")
TAB_QUERIES: dict[str, str] = {
    "ALL": "", "Promotions": "category:promotions", "Updates": "category:updates",
    "Social": "category:social", "Forums": "category:forums", "Primary": "category:primary",
}
SANKEY_HEADERS: tuple[tuple[str, str], ...] = (
    ("SOURCE", "Sender Clusters"), ("AXIS 1 · SLATE", "Inbox Category"),
    ("AXIS 2 · DOMAIN", "Top-Level Label"), ("AXIS 3 · SIGNALS", "Purpose & Disposition"),
)
_CH_CX, _CH_CY, _R_IN, _R_OUT, _R_BRACKET = 460.0, 286.0, 152.0, 166.0, 178.0
_SECTOR_DOMAIN, _SECTOR_CAT, _SECTOR_PILL = (106.0, 254.0), (274.0, 350.0), (10.0, 86.0)


def _esc(v: object) -> str: return html.escape(str(v), quote=True)
def _slug(s: str) -> str: return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-") or "item"
def _fit(s: str, n: int) -> str: return s if len(s) <= n else s[: n - 1].rstrip() + "…"
def _join_q(*parts: str) -> str: return " ".join(p.strip() for p in parts if p and p.strip())


def _nice_max(raw_max: float) -> int:
    if raw_max <= 0:
        return 4
    exp = 10 ** math.floor(math.log10(raw_max))
    for mult in (1.0, 2.0, 2.5, 4.0, 5.0, 6.0, 8.0, 10.0):
        cand = int(math.ceil(mult * exp))
        if cand >= raw_max and cand >= 2:
            return cand if cand % 2 == 0 else cand + 1
    top = int(math.ceil(raw_max))
    return top if top % 2 == 0 else top + 1


def _hex(val: object, fallback: str = "#64748b") -> str:
    s = str(val or "").strip()
    return s if re.fullmatch(r"#[0-9a-fA-F]{3,8}", s) else fallback


def _ribbon_fill(color: str, stroke: str) -> str:
    safe_color, safe_stroke = _hex(color, ""), _hex(stroke, "")
    c = safe_color.lstrip("#")
    if len(c) == 6 and safe_stroke:
        if (0.299 * int(c[0:2], 16) + 0.587 * int(c[2:4], 16) + 0.114 * int(c[4:6], 16)) > 196.0:
            return safe_stroke
    return safe_color or safe_stroke or "#64748b"


def _resolve_y(desired: list[float], min_pitch: float, y_min: float, y_max: float) -> list[float]:
    n = len(desired)
    if n <= 1:
        return [max(y_min, min(y_max, desired[0]))] if n == 1 else []
    pitch = min(min_pitch, (y_max - y_min) / (n - 1))
    ys = [max(y_min, min(y_max, y)) for y in desired]
    for i in range(1, n):
        ys[i] = max(ys[i], ys[i - 1] + pitch)
    if ys[-1] > y_max:
        ys[-1] = y_max
        for i in range(n - 2, -1, -1):
            ys[i] = min(ys[i], ys[i + 1] - pitch)
    return [max(y_min, min(y_max, y)) for y in ys]


def _polar(deg: float, r: float) -> tuple[float, float]:
    rad = math.radians(deg)
    return _CH_CX + r * math.cos(rad), _CH_CY + r * math.sin(rad)


def _arc_path(a0: float, a1: float, r_in: float, r_out: float) -> str:
    x0, y0 = _polar(a0, r_out)
    x1, y1 = _polar(a1, r_out)
    x2, y2 = _polar(a1, r_in)
    x3, y3 = _polar(a0, r_in)
    lg = 1 if (a1 - a0) > 180.0 else 0
    return f"M {x0:.1f},{y0:.1f} A {r_out:.1f},{r_out:.1f} 0 {lg},1 {x1:.1f},{y1:.1f} L {x2:.1f},{y2:.1f} A {r_in:.1f},{r_in:.1f} 0 {lg},0 {x3:.1f},{y3:.1f} Z"


def _bracket_path(a0: float, a1: float, r: float) -> str:
    x0, y0 = _polar(a0, r)
    x1, y1 = _polar(a1, r)
    return f"M {x0:.1f},{y0:.1f} A {r:.1f},{r:.1f} 0 {1 if (a1 - a0) > 180.0 else 0},1 {x1:.1f},{y1:.1f}"


def _axis_series(data: dict, axis: int, tab: str, weeks: list[dict]) -> list[dict]:
    is_all = tab == "ALL"
    if axis == 1:
        if a1 := data.get("axis1_series"):
            out: list[dict] = []
            for it in a1:
                name = it["name"]
                is_unc = name == "Open Uncategorized" or it.get("qterm") == "has:nouserlabels"
                if not is_all and not is_unc and name != tab:
                    continue
                vals = [
                    (int(w.get("uncat_total") or 0) if is_all else int(w.get("uncat_by_tab", {}).get(tab, 0)))
                    if is_unc else int(w.get("cat_by_tab", {}).get(name, 0))
                    for w in weeks
                ]
                out.append({"sid": _slug(name), "name": name, "qterm": it.get("qterm", ""), "color": _hex(it.get("color"), "#334155"), "stroke": _hex(it.get("stroke"), "#1e293b"), "values": vals})
            return out
        meta = next((t for t in data.get("tabs", []) if t.get("tab") == tab), {})
        return [
            {"sid": "cat", "name": "Categorized", "qterm": "-has:nouserlabels", "color": "#334155" if is_all else _hex(meta.get("color"), "#334155"), "stroke": "#1e293b" if is_all else _hex(meta.get("stroke"), "#1e293b"), "values": [int(w.get("cat_total") or 0) if is_all else int(w.get("cat_by_tab", {}).get(tab, 0)) for w in weeks]},
            {"sid": "uncat", "name": "Uncategorized", "qterm": "has:nouserlabels", "color": "#d97706" if is_all else _hex(meta.get("uncat_color"), "#d97706"), "stroke": "#b45309" if is_all else _hex(meta.get("uncat_stroke"), "#b45309"), "values": [int(w.get("uncat_total") or 0) if is_all else int(w.get("uncat_by_tab", {}).get(tab, 0)) for w in weeks]},
        ]
    key, field = ("domain_series", "domains_by_tab") if axis == 2 else ("signal_series", "signals_by_tab")
    return [
        {"sid": _slug(it["name"]), "name": it["name"], "qterm": it.get("qterm", ""), "color": _hex(it.get("color"), "#64748b"), "stroke": _hex(it.get("stroke"), "#475569"),
         "values": [sum(int(v) for v in w.get(field, {}).get(it["name"], {}).values()) if is_all else int(w.get(field, {}).get(it["name"], {}).get(tab, 0)) for w in weeks]}
        for it in data.get(key, [])
    ]


def _render_time_pane(axis: int, tab: str, weeks: list[dict], series_list: list[dict]) -> str:
    pad_l, pad_r, pad_t, pad_b = 42.0, 16.0, 12.0, 26.0
    plot_w, plot_h, y_base = 920.0 - pad_l - pad_r, 142.0 - pad_t - pad_b, 142.0 - pad_b
    cls = ' class="is-active"' if tab == "ALL" else ""
    parts = [f'<g data-tab-pane="{_esc(tab)}"{cls}>']
    if not weeks:
        return parts[0] + '<text x="460" y="74" text-anchor="middle" font-size="11" fill="#6b7280">No weekly data</text></g>'
    totals = [sum(s["values"][i] for s in series_list) for i in range(len(weeks))]
    ymax = _nice_max(max(totals) if totals else 0)
    for frac, tick, stroke in ((0.0, 0, "#cbd5e1"), (0.5, ymax // 2, "#eef2f7"), (1.0, ymax, "#eef2f7")):
        gy = y_base - frac * plot_h
        parts.append(f'<line x1="{pad_l:.1f}" y1="{gy:.1f}" x2="{pad_l + plot_w:.1f}" y2="{gy:.1f}" stroke="{stroke}" stroke-width="1"/><text x="{pad_l - 6:.1f}" y="{gy + 3.5:.1f}" text-anchor="end" font-size="9.5" fill="#64748b">{tick}</text>')
    slot_w, tab_q = plot_w / len(weeks), TAB_QUERIES.get(tab, "")
    bar_w = min(56.0, max(18.0, slot_w * 0.62))
    for i, w in enumerate(weeks):
        bx, w_lbl = pad_l + i * slot_w + (slot_w - bar_w) / 2.0, str(w.get("label", w.get("key", f"W{i + 1}")))
        date_q = _join_q(f"after:{w['after']}" if w.get("after") else "", f"before:{w['before']}" if w.get("before") else "")
        wk_q, y_cur = _join_q("-in:sent -in:chat", tab_q, date_q), y_base
        for s in series_list:
            val = s["values"][i]
            if val <= 0:
                continue
            seg_y = max(pad_t, y_cur - (val / ymax) * plot_h)
            seg_q = _join_q(s["qterm"], tab_q, "-in:sent -in:chat", date_q)
            is_unc = s.get("qterm") == "has:nouserlabels" or s["name"] in ("Open Uncategorized", "Uncategorized")
            note = (" (uncategorized backlog)" if is_unc else " (normalized baseline)") if (axis == 1 and not w.get("has_full_census", True)) else ""
            tip = f"{w_lbl} · {s['name']}: {val}{note}"
            parts.append(
                f'<rect class="nx-td-seg" x="{bx:.1f}" y="{seg_y:.1f}" width="{bar_w:.1f}" height="{max(0.8, y_cur - seg_y):.1f}" rx="1" '
                f'fill="{_hex(s["color"])}" stroke="{_hex(s["stroke"], "#475569")}" stroke-width="0.4" data-sid="{_esc(s["sid"])}" data-axis="{axis}" '
                f'data-series="{_esc(s["name"])}" data-week="{i}" data-val="{val}" data-label="{_esc(tip)}" data-query="{_esc(seg_q)}">'
                f'<title>{_esc(tip)}</title></rect>'
            )
            y_cur = seg_y
        parts.append(f'<text class="nx-td-xdate" x="{bx + bar_w / 2.0:.1f}" y="132" text-anchor="middle" font-size="9" fill="#475569" data-axis="{axis}" data-week="{i}" data-label="{_esc(w_lbl)}" data-query="{_esc(wk_q)}"><title>{_esc(w_lbl)} ({totals[i]} threads)</title>{_esc(_fit(w_lbl, 14))}</text>')
    return "".join(parts) + "</g>"


def render_time_chart_svg(data: dict, axis: int, horizon_id: str = "12w") -> str:
    """Render a single stacked weekly time-domain SVG for axis 1, 2, or 3."""
    if axis not in (1, 2, 3):
        raise ValueError(f"axis must be 1, 2, or 3, got {axis}")
    start = max(0, int({h["id"]: h for h in data.get("horizons", [])}.get(horizon_id, {}).get("week_start", 0)))
    weeks = list(data.get("weeks", []))[start:]
    aria = {1: "Axis 1 weekly volume: inbox categories and uncategorized threads", 2: "Axis 2 weekly volume by top-level domain label", 3: "Axis 3 weekly volume by purpose and signal label"}
    panes = "".join(_render_time_pane(axis, tab, weeks, _axis_series(data, axis, tab, weeks)) for tab in TABS)
    return f'<svg id="nx-td-svg-{axis}" class="nx-td-svg" data-axis="{axis}" data-horizon="{_esc(horizon_id)}" viewBox="0 0 920 142" width="100%" style="min-width:680px;display:block;height:auto;" role="img" aria-label="{_esc(aria[axis])}">{panes}</svg>'


def render_time_charts(data: dict, horizon_id: str = "12w") -> list[str]:
    """Return SSR SVGs for Axis 1, Axis 2, and Axis 3 weekly charts."""
    return [render_time_chart_svg(data, axis, horizon_id) for axis in (1, 2, 3)]


def _layout_sankey(nodes_by_id: dict[str, dict], links: list[dict]) -> tuple[dict[str, dict], dict[int, list[str]]]:
    in_sum: dict[str, int] = {}
    out_sum: dict[str, int] = {}
    for lnk in links:
        val = int(lnk["value"])
        out_sum[lnk["source"]] = out_sum.get(lnk["source"], 0) + val
        in_sum[lnk["target"]] = in_sum.get(lnk["target"], 0) + val
    cols: dict[int, list[str]] = {0: [], 1: [], 2: [], 3: []}
    vals: dict[str, int] = {}
    for nid, node in nodes_by_id.items():
        v, col = max(in_sum.get(nid, 0), out_sum.get(nid, 0)), int(node.get("column", 0))
        if v > 0 and col in cols:
            cols[col].append(nid)
            vals[nid] = v
    y_top, avail_h, base_gap = 54.0, 484.0, 10.0
    scales = [max(0.01, (avail_h - max(0, len(ns) - 1) * base_gap) / sum(vals[n] for n in ns)) for ns in cols.values() if ns]
    scale, col_x, geom = (min(scales) if scales else 1.0), {0: 24.0, 1: 300.0, 2: 590.0, 3: 896.0}, {}
    tail_nodes, last_nodes = {"dom_other", "dom_uncat", "sig_steer", "src_tail"}, {"dom_uncat", "sig_steer"}
    for col, nids in cols.items():
        nids.sort(key=lambda nid: (1 if nid in tail_nodes else 0, 1 if nid in last_nodes else 0, -vals[nid], nodes_by_id[nid].get("label", nid)))
        if not nids:
            continue
        heights = [max(3.0, vals[n] * scale) for n in nids]
        gap = min(base_gap, max(3.0, (avail_h - sum(heights)) / max(1, len(nids) - 1))) if len(nids) > 1 else 0.0
        if sum(heights) + gap * (len(nids) - 1) > avail_h:
            shrink = (avail_h - gap * (len(nids) - 1)) / sum(heights)
            heights = [max(2.0, h * shrink) for h in heights]
        cur_y = y_top + max(0.0, (avail_h - sum(heights) - gap * max(0, len(nids) - 1)) / 2.0)
        for nid, h in zip(nids, heights):
            geom[nid] = {"x": col_x[col], "y": cur_y, "h": h, "cy": cur_y + h / 2.0, "col": col, "val": vals[nid], "in_off": 0.0, "out_off": 0.0, "in_tot": in_sum.get(nid, 0), "out_tot": out_sum.get(nid, 0)}
            cur_y += h + gap
    return geom, cols


def _render_sankey_pane(tab: str, nodes_by_id: dict[str, dict], raw_links: list[dict]) -> str:
    links = [l for l in raw_links if int(l.get("value", 0)) > 0 and l.get("source") in nodes_by_id and l.get("target") in nodes_by_id and (tab == "ALL" or l.get("tab") == tab)]
    cls = ' class="is-active"' if tab == "ALL" else ""
    parts = [f'<g data-tab-pane="{_esc(tab)}"{cls}>']
    if not links:
        return parts[0] + '<text x="460" y="290" text-anchor="middle" font-size="12" fill="#6b7280">No threads in this tab</text></g>'
    geom, cols = _layout_sankey(nodes_by_id, links)
    bar_w = 8.0
    for col, (xh, anc) in enumerate(((24, "start"), (300, "start"), (590, "start"), (904, "end"))):
        parts.append(f'<line x1="{xh + 4 if col < 3 else 900}" y1="46" x2="{xh + 4 if col < 3 else 900}" y2="544" stroke="#f1f5f9" stroke-width="1"/><text x="{xh}" y="19" text-anchor="{anc}" font-size="9.5" font-weight="600" letter-spacing="0.05em" fill="#64748b">{_esc(SANKEY_HEADERS[col][0])}</text><text x="{xh}" y="34" text-anchor="{anc}" font-size="10.5" fill="#334155">{_esc(SANKEY_HEADERS[col][1])}</text>')
    for lnk in sorted(links, key=lambda l: (geom[l["source"]]["col"], geom[l["source"]]["cy"], geom[l["target"]]["cy"])):
        src, tgt, val = lnk["source"], lnk["target"], int(lnk["value"])
        sg, tg = geom[src], geom[tgt]
        h0, h1 = (val / max(1, sg["out_tot"])) * sg["h"], (val / max(1, tg["in_tot"])) * tg["h"]
        y0t, y0b, y1t, y1b = sg["y"] + sg["out_off"], sg["y"] + sg["out_off"] + h0, tg["y"] + tg["in_off"], tg["y"] + tg["in_off"] + h1
        sg["out_off"], tg["in_off"] = sg["out_off"] + h0, tg["in_off"] + h1
        x0, x1 = sg["x"] + bar_w, tg["x"]
        mx, y0m, y1m = (x0 + x1) / 2.0, (y0t + y0b) / 2.0, (y1t + y1b) / 2.0
        rib_d = f"M {x0:.1f},{y0t:.1f} C {mx:.1f},{y0t:.1f} {mx:.1f},{y1t:.1f} {x1:.1f},{y1t:.1f} L {x1:.1f},{y1b:.1f} C {mx:.1f},{y1b:.1f} {mx:.1f},{y0b:.1f} {x0:.1f},{y0b:.1f} Z"
        hit_d = f"M {x0:.1f},{y0m:.1f} C {mx:.1f},{y0m:.1f} {mx:.1f},{y1m:.1f} {x1:.1f},{y1m:.1f}"
        sn, tn = nodes_by_id[src], nodes_by_id[tgt]
        lbl = f"{sn.get('label', src)} → {tn.get('label', tgt)}"
        q = lnk.get("gmail_query") or _join_q(sn.get("gmail_query", ""), tn.get("gmail_query", ""))
        fill = _ribbon_fill(sn.get("color", "#64748b"), sn.get("stroke", "#475569"))
        parts.append(f'<g class="nx-sk-link" data-lkey="{_esc(src + "->" + tgt + ":" + str(lnk.get("tab", tab)))}" data-src="{_esc(src)}" data-tgt="{_esc(tgt)}" data-label="{_esc(lbl)}" data-val="{val}" data-query="{_esc(q)}"><title>{_esc(lbl)} ({val})</title><path class="nx-sk-rib" d="{rib_d}" fill="{_hex(fill)}"/><path class="nx-sk-link-hit" d="{hit_d}" fill="none" stroke="transparent" stroke-width="{max(10.0, max(h0, h1)):.1f}"/></g>')
    hit_w, max_c = {0: 196.0, 1: 160.0, 2: 148.0, 3: 144.0}, {0: 34, 1: 22, 2: 26, 3: 24}
    for col, nids in cols.items():
        s_ids = sorted(nids, key=lambda nid: geom[nid]["cy"])
        for nid, ly in zip(s_ids, _resolve_y([geom[n]["cy"] for n in s_ids], 13.5, 58.0, 534.0)):
            g, node, is_r = geom[nid], nodes_by_id[nid], col == 3
            bx, lbl_x, anc, full = g["x"], (888.0 if is_r else g["x"] + bar_w + 6.0), ("end" if is_r else "start"), str(node.get("label", nid))
            tick = "" if abs(ly - g["cy"]) <= 1.5 else f'<line x1="{bx - 1.0 if is_r else bx + bar_w + 1.0:.1f}" y1="{g["cy"]:.1f}" x2="{lbl_x + 3.0 if is_r else lbl_x - 2.0:.1f}" y2="{ly:.1f}" stroke="#cbd5e1" stroke-width="0.9"/>'
            hx = (bx + bar_w + 2.0 - hit_w[col]) if is_r else (bx - 2.0)
            parts.append(
                f'<g class="nx-sk-node" data-node-id="{_esc(nid)}" data-col="{col}" data-label="{_esc(full)}" data-val="{g["val"]}" data-query="{_esc(node.get("gmail_query", ""))}">'
                f'<title>{_esc(full)} ({g["val"]} threads)</title><rect class="nx-sk-node-hit" x="{hx:.1f}" y="{min(g["y"], ly - 7):.1f}" width="{hit_w[col]:.1f}" height="{max(g["h"], 14.0):.1f}" fill="transparent"/>'
                f'{tick}<rect class="nx-sk-bar" x="{bx:.1f}" y="{g["y"]:.1f}" width="{bar_w:.1f}" height="{g["h"]:.1f}" rx="1" fill="{_hex(node.get("color"), "#334155")}" stroke="{_hex(node.get("stroke"), "#1e293b")}" stroke-width="0.5"/>'
                f'<text x="{lbl_x:.1f}" y="{ly + 3.3:.1f}" text-anchor="{anc}" font-size="9.5" fill="#1e293b">{_esc(_fit(full, max_c[col]))} <tspan fill="#64748b">{g["val"]}</tspan></text></g>'
            )
    return "".join(parts) + "</g>"


def render_sankey_svg(data: dict) -> str:
    """Render the 4-column Sankey routing diagram SVG with all 6 tab panes."""
    sankey = data.get("sankey", {})
    nodes_by_id = {n["id"]: n for n in sankey.get("nodes", [])}
    panes = "".join(_render_sankey_pane(tab, nodes_by_id, list(sankey.get("links", []))) for tab in TABS)
    return f'<svg id="nx-sankey-svg" class="nx-sk-svg" viewBox="0 0 920 560" width="100%" style="min-width:700px;display:block;height:auto;" role="img" aria-label="Four-column email routing flow Sankey diagram">{panes}</svg>'


def _alloc_sector(items: list[dict], start_deg: float, end_deg: float, reverse: bool = False) -> list[dict]:
    active = [it for it in items if float(it.get("val", 0)) > 0]
    n = len(active)
    if n == 0:
        return []
    span, gap = end_deg - start_deg, (min(1.8, ((end_deg - start_deg) * 0.22) / (n - 1)) if n > 1 else 0.0)
    usable = max(1.0, span - gap * max(0, n - 1))
    total = sum(float(it["val"]) for it in active)
    raw = [max(min(3.2, (usable / n) * 0.55), (float(it["val"]) / total) * usable) for it in active]
    scale, out, cur = usable / sum(raw), [], (end_deg if reverse else start_deg)
    for it, r in zip(active, raw):
        d = r * scale
        a0, a1 = (cur - d, cur) if reverse else (cur, cur + d)
        out.append({**it, "a0": a0, "a1": a1, "mid": (a0 + a1) / 2.0})
        cur = (a0 - gap) if reverse else (a1 + gap)
    return out


def _collect_chord_ribbons(matrix: list[dict], macros: list[dict], macro_map: dict[str, dict], pill_map: dict[str, dict], cat_q: dict[str, str], tab: str) -> list[dict]:
    is_all, ribbons, cp_agg = tab == "ALL", [], {}
    for e in matrix:
        mn, pn, tb = e["macro"], e["pill"], e.get("tab_breakdown", {})
        if mn not in macro_map or pn not in pill_map:
            continue
        if is_all:
            v = sum(int(x) for x in tb.values()) if tb else int(e.get("count", 0))
            for tn, tv in tb.items():
                if int(tv) > 0:
                    cp_agg[(tn, pn)] = cp_agg.get((tn, pn), 0) + int(tv)
        else:
            v = int(tb.get(tab, 0))
            if v > 0:
                cp_agg[(tab, pn)] = cp_agg.get((tab, pn), 0) + v
        if v > 0 and macro_map[mn]["val"] > 0 and pill_map[pn]["val"] > 0:
            mr, pr = macro_map[mn], pill_map[pn]
            ribbons.append({"src": mr["id"], "tgt": pr["id"], "val": v, "label": f"{mn} ↔ {pn}", "color": _ribbon_fill(mr["color"], mr["stroke"]), "query": _join_q(mr["query"], pr["query"])})
    for m in macros:
        for tn, tv in m["by_tab"].items():
            if int(tv) > 0 and (is_all or tn == tab):
                ribbons.append({"src": f"cat:{_slug(tn)}", "tgt": m["id"], "val": int(tv), "label": f"{tn} ↔ {m['name']}", "color": _ribbon_fill(m["color"], m["stroke"]), "query": _join_q(cat_q.get(tn, ""), m["query"])})
    for (tn, pn), tv in cp_agg.items():
        pr = pill_map[pn]
        if tv > 0 and pr["val"] > 0:
            ribbons.append({"src": f"cat:{_slug(tn)}", "tgt": pr["id"], "val": tv, "label": f"{tn} ↔ {pn}", "color": _ribbon_fill(pr["color"], pr["stroke"]), "query": _join_q(cat_q.get(tn, ""), pr["query"])})
    return ribbons


def _build_chord_data(chord: dict, tab: str) -> tuple[list[dict], list[dict], list[dict], list[dict]]:
    tab_q, is_all = TAB_QUERIES.get(tab, ""), tab == "ALL"
    cat_q = {c["name"]: c.get("gmail_query", TAB_QUERIES.get(c["name"], "")) for c in chord.get("categories", [])}
    cats = [{"id": f"cat:{_slug(c['name'])}", "axis": 1, "name": c["name"], "val": int(c.get("total_7d", 0)), "share": c.get("share_pct"), "color": _hex(c.get("color"), "#334155"), "stroke": _hex(c.get("stroke"), "#1e293b"), "query": cat_q[c["name"]]} for c in chord.get("categories", []) if (is_all or c["name"] == tab) and int(c.get("total_7d", 0)) > 0]
    macros, macro_map = [], {}
    for m in chord.get("macros", []):
        bt = m.get("by_tab", {})
        val = int(m.get("count_7d", sum(bt.values()))) if is_all else int(bt.get(tab, 0))
        rec = {"id": f"mac:{_slug(m['name'])}", "axis": 2, "name": m["name"], "val": val, "by_tab": bt, "share": m.get("share_pct") if is_all else None, "color": _hex(m.get("color"), "#64748b"), "stroke": _hex(m.get("stroke"), "#334155"), "query": _join_q(m.get("gmail_query", ""), tab_q)}
        macro_map[m["name"]] = rec
        if val > 0:
            macros.append(rec)
    matrix, pill_tot = chord.get("matrix", []), {}
    for e in matrix:
        tb = e.get("tab_breakdown", {})
        pill_tot[e["pill"]] = pill_tot.get(e["pill"], 0) + ((sum(int(x) for x in tb.values()) if tb else int(e.get("count", 0))) if is_all else int(tb.get(tab, 0)))
    pills, pill_map = [], {}
    for p in chord.get("pills", []):
        rec = {"id": f"pil:{_slug(p['name'])}", "axis": 3, "name": p["name"], "val": pill_tot.get(p["name"], 0), "share": None, "color": _hex(p.get("color"), "#d97706"), "stroke": _hex(p.get("stroke"), "#b45309"), "query": _join_q(p.get("qterm", ""), tab_q)}
        pill_map[p["name"]] = rec
        if rec["val"] > 0:
            pills.append(rec)
    for grp, denom in ((cats, max(1, sum(x["val"] for x in cats))), (macros, max(1, sum(x["val"] for x in macros)))):
        for x in grp:
            x["disp_pct"] = x["share"] if (is_all and x["share"] is not None) else round(100.0 * x["val"] / denom, 1)
    valid = {x["id"] for x in cats + macros + pills}
    ribbons = [r for r in _collect_chord_ribbons(matrix, macros, macro_map, pill_map, cat_q, tab) if r["src"] in valid and r["tgt"] in valid]
    for grp in (cats, macros, pills):
        grp.sort(key=lambda x: -x["val"])
    return cats, macros, pills, ribbons


def _render_chord_ribbons(ribbons: list[dict], arc_map: dict[str, dict]) -> list[str]:
    slots: dict[str, list[tuple[int, str]]] = {aid: [] for aid in arc_map}
    for i, r in enumerate(ribbons):
        slots[r["src"]].append((i, r["tgt"]))
        slots[r["tgt"]].append((i, r["src"]))
    angles: dict[tuple[int, str], tuple[float, float]] = {}
    for aid, entries in slots.items():
        arc = arc_map[aid]
        # Slots advance CW (a0 -> a1), so sorting targets CCW from arc["mid"] eliminates all same-arc crossings.
        entries.sort(key=lambda pair: (arc["mid"] - arc_map[pair[1]]["mid"]) % 360.0)
        total, cur, span = max(1, sum(ribbons[i]["val"] for i, _ in entries)), arc["a0"], arc["a1"] - arc["a0"]
        for i, _ in entries:
            d = (ribbons[i]["val"] / total) * span
            angles[(i, aid)], cur = (cur, cur + d), cur + d
    out: list[str] = []
    for i in sorted(range(len(ribbons)), key=lambda idx: -ribbons[idx]["val"]):
        r = ribbons[i]
        (sa0, sa1), (ta0, ta1) = angles[(i, r["src"])], angles[(i, r["tgt"])]
        (sx0, sy0), (sx1, sy1), (tx0, ty0), (tx1, ty1) = _polar(sa0, _R_IN), _polar(sa1, _R_IN), _polar(ta0, _R_IN), _polar(ta1, _R_IN)
        d = f"M {sx0:.1f},{sy0:.1f} A {_R_IN:.1f},{_R_IN:.1f} 0 {1 if (sa1 - sa0) > 180.0 else 0},1 {sx1:.1f},{sy1:.1f} Q {_CH_CX:.1f},{_CH_CY:.1f} {tx0:.1f},{ty0:.1f} A {_R_IN:.1f},{_R_IN:.1f} 0 {1 if (ta1 - ta0) > 180.0 else 0},1 {tx1:.1f},{ty1:.1f} Q {_CH_CX:.1f},{_CH_CY:.1f} {sx0:.1f},{sy0:.1f} Z"
        out.append(f'<path class="nx-ch-ribbon" d="{d}" fill="{_hex(r["color"])}" data-rkey="{_esc(r["src"] + "~" + r["tgt"])}" data-src="{_esc(r["src"])}" data-tgt="{_esc(r["tgt"])}" data-label="{_esc(r["label"])}" data-val="{r["val"]}" data-query="{_esc(r["query"])}"><title>{_esc(r["label"])} ({r["val"]})</title></path>')
    return out


def _render_chord_side(items: list[dict], side: str) -> list[str]:
    if not items:
        return []
    ordered = sorted(items, key=lambda it: _polar(it["mid"], _R_BRACKET)[1])
    ys = _resolve_y([_polar(it["mid"], _R_BRACKET)[1] for it in ordered], 15.0, 40.0, 524.0)
    is_left, out = side == "left", []
    for it, ly in zip(ordered, ys):
        (px, py), (bx, by) = _polar(it["mid"], _R_OUT + 1.0), _polar(it["mid"], _R_BRACKET + 8.0)
        kx, stub, tx, anc, hx = (min(bx, 272.0), 264.0, 260.0, "end", 16.0) if is_left else (max(bx, 648.0), 656.0, 660.0, "start", 654.0)
        metric = f"{it['disp_pct']:.1f}%" if it.get("disp_pct") is not None else f"{it['val']}"
        leader = f"M {px:.1f},{py:.1f} L {bx:.1f},{by:.1f} L {kx:.1f},{ly:.1f} L {stub:.1f},{ly:.1f}"
        out.append(
            f'<g class="nx-ch-arc" data-carc="{_esc(it["id"])}" data-axis="{it["axis"]}" data-label="{_esc(it["name"])}" data-val="{it["val"]}" data-query="{_esc(it["query"])}">'
            f'<title>{_esc(it["name"])} ({it["val"]} · {metric})</title>'
            f'<path class="nx-ch-slice" d="{_arc_path(it["a0"], it["a1"], _R_IN, _R_OUT)}" fill="{_hex(it["color"])}" stroke="{_hex(it["stroke"], "#1e293b")}" stroke-width="0.6"/>'
            f'<path class="nx-ch-arc-hit" d="{_arc_path(it["a0"], it["a1"], _R_IN - 8.0, _R_OUT + 8.0)}" fill="transparent"/>'
            f'<path d="{leader}" fill="none" stroke="#cbd5e1" stroke-width="0.9"/><rect class="nx-ch-arc-hit" x="{hx:.1f}" y="{ly - 7.5:.1f}" width="248" height="15" fill="transparent"/>'
            f'<text x="{tx:.1f}" y="{ly + 3.4:.1f}" text-anchor="{anc}" font-size="10" fill="#1e293b">{_esc(_fit(it["name"], 26) + " (" + metric + ")")}</text></g>'
        )
    return out


def _render_chord_pane(tab: str, chord: dict) -> str:
    cats, macros, pills, ribbons = _build_chord_data(chord, tab)
    cls = ' class="is-active"' if tab == "ALL" else ""
    parts = [f'<g data-tab-pane="{_esc(tab)}"{cls}>']
    if not (cats or macros or pills):
        return parts[0] + '<text x="460" y="290" text-anchor="middle" font-size="12" fill="#6b7280">No threads in this tab</text></g>'
    m_arcs, c_arcs, p_arcs = _alloc_sector(macros, *_SECTOR_DOMAIN, True), _alloc_sector(cats, *_SECTOR_CAT), _alloc_sector(pills, *_SECTOR_PILL)
    arc_map = {a["id"]: a for a in m_arcs + c_arcs + p_arcs}
    parts.append(
        f'<path d="{_bracket_path(*_SECTOR_DOMAIN, _R_BRACKET)}" fill="none" stroke="#334155" stroke-width="1.5"/>'
        f'<path d="{_bracket_path(*_SECTOR_CAT, _R_BRACKET)}" fill="none" stroke="#94a3b8" stroke-width="1.5"/>'
        f'<path d="{_bracket_path(*_SECTOR_PILL, _R_BRACKET)}" fill="none" stroke="#d97706" stroke-width="1.5"/>'
        '<text x="20" y="22" text-anchor="start" font-size="10" font-weight="600" letter-spacing="0.04em" fill="#334155">AXIS 2 · DOMAIN (SHARE %)</text>'
        '<text x="900" y="22" text-anchor="end" font-size="10" font-weight="600" letter-spacing="0.04em" fill="#475569">AXIS 1 · INBOX CATEGORY (SHARE %)</text>'
        '<text x="900" y="552" text-anchor="end" font-size="10" font-weight="600" letter-spacing="0.04em" fill="#b45309">AXIS 3 · PURPOSE, STARRED &amp; IMPORTANCE</text>'
        '<text x="20" y="552" text-anchor="start" font-size="9.5" fill="#6b7280">Click any arc or ribbon to inspect intersections</text>'
    )
    parts.extend(_render_chord_ribbons(ribbons, arc_map))
    parts.extend(_render_chord_side(m_arcs, "left"))
    parts.extend(_render_chord_side(c_arcs + p_arcs, "right"))
    return "".join(parts) + "</g>"


def render_chord_svg(data: dict) -> str:
    """Render the 3-sector Trifecta radial chord SVG with all 6 tab panes."""
    chord = data.get("chord", {})
    panes = "".join(_render_chord_pane(tab, chord) for tab in TABS)
    return f'<svg id="nx-chord-svg" class="nx-ch-svg" viewBox="0 0 920 560" width="100%" style="min-width:700px;display:block;height:auto;" role="img" aria-label="Three-sector Trifecta radial chord diagram">{panes}</svg>'
