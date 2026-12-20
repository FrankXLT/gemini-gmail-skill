#!/usr/bin/env python3
"""Deterministic generator for release/examples/sample-data.json (v3.5.1-hybrid-quiet-trifecta)."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from report_builder import (
    AXIS1_SERIES,
    DOMAIN_SERIES,
    PAYLOAD_VERSION,
    SCHEMA_VERSION,
    SIGNAL_SERIES,
    TAB_ORDER,
    TABS_META,
)

GENERATED_AT = "2026-12-20"

WEEK_SPECS: tuple[tuple[str, str, str, str], ...] = (
    ("2026-09-27", "Sep 27\u2013Oct 3", "2026/09/27", "2026/10/04"),
    ("2026-10-04", "Oct 4\u201310", "2026/10/04", "2026/10/11"),
    ("2026-10-11", "Oct 11\u201317", "2026/10/11", "2026/10/18"),
    ("2026-10-18", "Oct 18\u201324", "2026/10/18", "2026/10/25"),
    ("2026-10-25", "Oct 25\u201331", "2026/10/25", "2026/11/01"),
    ("2026-11-01", "Nov 1\u20137", "2026/11/01", "2026/11/08"),
    ("2026-11-08", "Nov 8\u201314", "2026/11/08", "2026/11/15"),
    ("2026-11-15", "Nov 15\u201321", "2026/11/15", "2026/11/22"),
    ("2026-11-22", "Nov 22\u201328", "2026/11/22", "2026/11/29"),
    ("2026-11-29", "Nov 29\u2013Dec 5", "2026/11/29", "2026/12/06"),
    ("2026-12-06", "Dec 6\u201312", "2026/12/06", "2026/12/13"),
    ("2026-12-13", "Dec 13\u201319", "2026/12/13", "2026/12/20"),
)

WEEK_SCALES: tuple[float, ...] = (0.68, 0.72, 0.75, 0.78, 0.80, 0.84, 0.86, 0.89, 0.92, 0.95, 0.97, 1.00)

UNCAT_BY_WEEK: tuple[tuple[int, int, int, int, int], ...] = (
    (116, 22, 18, 4, 8), (102, 19, 15, 3, 7), (91, 17, 13, 3, 6), (78, 15, 11, 2, 5),
    (66, 13, 10, 2, 4), (52, 11, 8, 2, 3), (41, 9, 7, 1, 3), (31, 7, 6, 1, 2),
    (22, 6, 4, 1, 2), (14, 5, 3, 1, 1), (7, 3, 2, 0, 1), (3, 2, 1, 0, 0),
)

W11_DOMAINS: dict[str, tuple[int, int, int, int, int]] = {
    "Shopping & Retail": (160, 42, 2, 0, 0),
    "Dining & Entertainment": (74, 20, 4, 0, 0),
    "Finance & Insurance": (2, 36, 0, 0, 2),
    "Personal & Family": (2, 4, 14, 0, 14),
    "Technology & Software": (8, 18, 2, 10, 2),
    "Work & Career": (2, 12, 4, 2, 4),
    "Education": (4, 6, 2, 2, 2),
    "News & Media": (30, 4, 3, 2, 0),
    "Home & Utilities": (2, 10, 0, 0, 0),
    "Health & Wellness": (2, 4, 0, 0, 2),
    "Travel & Transit": (8, 3, 2, 0, 0),
    "Government & Civic": (0, 2, 4, 0, 0),
}

W11_SIGNALS: dict[str, tuple[int, int, int, int, int]] = {
    "Digest": (112, 14, 8, 12, 0),
    "Orders": (4, 34, 0, 0, 0),
    "Receipts": (1, 23, 0, 0, 0),
    "Statements": (0, 18, 0, 0, 0),
    "Action-Event": (0, 9, 4, 0, 3),
    "Action-Reminder": (0, 8, 1, 0, 1),
    "Action-Review": (0, 5, 1, 0, 3),
    "Security": (0, 7, 0, 0, 1),
    "IMPORTANT": (0, 19, 2, 1, 14),
    "STARRED": (1, 10, 3, 1, 13),
}

CHORD_MATRIX_SPECS: tuple[tuple[str, str, dict[str, int], str], ...] = (
    ("Shopping & Retail", "Digest", {"Promotions": 58, "Updates": 2, "Social": 1}, "Weekly retail circular"),
    ("Shopping & Retail", "Orders", {"Promotions": 4, "Updates": 24}, "Order #10482 confirmation"),
    ("Shopping & Retail", "Receipts", {"Promotions": 1, "Updates": 11}, "Settled receipt #8841"),
    ("Dining & Entertainment", "Digest", {"Promotions": 22, "Updates": 2, "Social": 2}, "Weekend menu digest"),
    ("Dining & Entertainment", "Orders", {"Updates": 8}, "Delivery tracking update"),
    ("Dining & Entertainment", "Receipts", {"Updates": 9}, "Bistro itemized receipt"),
    ("Dining & Entertainment", "Action-Event", {"Updates": 3, "Social": 1}, "Table reservation confirmed"),
    ("Finance & Insurance", "Statements", {"Updates": 12}, "Monthly account statement"),
    ("Finance & Insurance", "Security", {"Updates": 4, "Primary": 1}, "New device sign-in alert"),
    ("Finance & Insurance", "IMPORTANT", {"Updates": 10, "Primary": 2}, "Direct deposit notice"),
    ("Personal & Family", "Action-Event", {"Social": 3, "Primary": 3}, "Sunday dinner invite"),
    ("Personal & Family", "IMPORTANT", {"Social": 1, "Primary": 4}, "Family travel thread"),
    ("Personal & Family", "STARRED", {"Promotions": 1, "Updates": 2, "Social": 2, "Primary": 11}, "Rescued family reply"),
    ("Technology & Software", "Digest", {"Promotions": 4, "Updates": 6, "Forums": 10}, "Release notes digest"),
    ("Technology & Software", "Action-Review", {"Updates": 3, "Social": 1}, "CI workflow review"),
    ("Technology & Software", "Security", {"Updates": 3}, "API token expiry notice"),
    ("Work & Career", "Action-Review", {"Updates": 2, "Primary": 3}, "Design spec sign-off"),
    ("Work & Career", "IMPORTANT", {"Updates": 5, "Social": 1, "Forums": 1, "Primary": 4}, "Sprint review notes"),
    ("Work & Career", "STARRED", {"Updates": 4, "Social": 1, "Forums": 1, "Primary": 1}, "Project milestone thread"),
    ("Education", "Action-Event", {"Updates": 3}, "Seminar calendar invite"),
    ("Education", "IMPORTANT", {"Updates": 2, "Primary": 2}, "Term registration notice"),
    ("Education", "STARRED", {"Updates": 2, "Primary": 1}, "Advisor feedback"),
    ("News & Media", "Digest", {"Promotions": 24, "Updates": 2, "Social": 3, "Forums": 2}, "Morning news briefing"),
    ("Home & Utilities", "Orders", {"Updates": 2}, "Filter replacement order"),
    ("Home & Utilities", "Statements", {"Updates": 6}, "Monthly utility statement"),
    ("Home & Utilities", "Action-Reminder", {"Updates": 2}, "Meter reading reminder"),
    ("Health & Wellness", "Action-Reminder", {"Updates": 4, "Primary": 1}, "Annual checkup reminder"),
    ("Health & Wellness", "IMPORTANT", {"Updates": 2, "Primary": 2}, "Lab results available"),
    ("Travel & Transit", "Digest", {"Promotions": 4, "Updates": 2, "Social": 2}, "Route status digest"),
    ("Travel & Transit", "Receipts", {"Updates": 3}, "Rail ticket receipt"),
    ("Travel & Transit", "Action-Event", {"Updates": 3}, "Flight itinerary update"),
    ("Government & Civic", "Action-Reminder", {"Updates": 2, "Social": 1}, "Quarterly filing reminder"),
    ("Government & Civic", "STARRED", {"Updates": 2}, "Civic permit confirmation"),
)


def _tab_dict(values: tuple[int, int, int, int, int]) -> dict[str, int]:
    """Map a 5-tuple ordered by TAB_ORDER to a tab-keyed dictionary."""
    return {tab: values[idx] for idx, tab in enumerate(TAB_ORDER)}


def _scale_matrix(base: dict[str, tuple[int, int, int, int, int]], scale: float) -> dict[str, dict[str, int]]:
    """Scale a Week 11 domain or signal tab matrix deterministically while preserving non-zero bins."""
    if scale == 1.0:
        return {name: _tab_dict(counts) for name, counts in base.items()}
    return {
        name: _tab_dict(tuple(max(1, round(v * scale)) if v > 0 else 0 for v in counts))  # type: ignore[arg-type]
        for name, counts in base.items()
    }


def _build_weeks() -> list[dict[str, Any]]:
    """Build 12 weekly buckets ending before 2026/12/20 with full Week 11 census parity."""
    weeks: list[dict[str, Any]] = []
    for idx, (key, label, after, before) in enumerate(WEEK_SPECS):
        is_w11 = idx == len(WEEK_SPECS) - 1
        domains_by_tab = _scale_matrix(W11_DOMAINS, WEEK_SCALES[idx])
        signals_by_tab = _scale_matrix(W11_SIGNALS, WEEK_SCALES[idx])
        cat_by_tab = {t: sum(domains_by_tab[m][t] for m in domains_by_tab) for t in TAB_ORDER}
        uncat_by_tab = _tab_dict(UNCAT_BY_WEEK[idx])
        cat_total, uncat_total = sum(cat_by_tab.values()), sum(uncat_by_tab.values())
        weeks.append({
            "index": idx, "key": key, "label": label, "after": after, "before": before,
            "has_full_census": is_w11, "is_normalized_baseline": not is_w11,
            "uncat_total": uncat_total, "uncat_by_tab": uncat_by_tab,
            "cat_total": cat_total, "cat_by_tab": cat_by_tab, "total": cat_total + uncat_total,
            "domains_by_tab": domains_by_tab, "signals_by_tab": signals_by_tab,
            "gmail_query_uncat": f"has:nouserlabels -in:sent -in:chat after:{after} before:{before}",
            "gmail_query_all": f"-in:sent -in:chat after:{after} before:{before}",
        })
    return weeks


def _build_horizons(weeks: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Build 12w, 30d, and 7d horizon descriptors derived from the 12 weekly buckets."""
    specs = (("12w", 0, "Sep 27 \u2013 Dec 19, 2026"), ("30d", 8, "Nov 22 \u2013 Dec 19, 2026"), ("7d", 11, "Dec 13 \u2013 Dec 19, 2026"))
    return [
        {
            "id": hid, "label": hid, "week_start": start_idx,
            "after": weeks[start_idx]["after"], "before": weeks[-1]["before"], "range": rng,
            "gmail_query": f"-in:sent -in:chat after:{weeks[start_idx]['after']} before:{weeks[-1]['before']}",
        }
        for hid, start_idx, rng in specs
    ]


def _build_tabs(weeks: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Build per-tab rollup entries anchored to Quiet UI Slate/Amber colors and Week 11 counts."""
    w11 = weeks[-1]
    return [
        {
            **meta,
            "total_7d": w11["cat_by_tab"][meta["tab"]] + w11["uncat_by_tab"][meta["tab"]],
            "cat_7d": w11["cat_by_tab"][meta["tab"]], "uncat_7d": w11["uncat_by_tab"][meta["tab"]],
            "uncat_12w": sum(w["uncat_by_tab"][meta["tab"]] for w in weeks),
            "uncat_30d": sum(w["uncat_by_tab"][meta["tab"]] for w in weeks[8:]),
            "gmail_query_7d": f"category:{meta['id']} after:{w11['after']} before:{w11['before']} -in:sent -in:chat",
        }
        for meta in TABS_META
    ]


def _build_labels(weeks: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Build all 24 label ledger summaries (12 Tier B + 9 Tier A + 3 Paperless/*)."""
    w11 = weeks[-1]
    labels: list[dict[str, Any]] = [
        {
            "name": d["name"], "group": "Macro", "bg": d["color"], "dot": d["stroke"],
            "count_7d": sum(w11["domains_by_tab"][d["name"]].values()),
            "by_tab_7d": w11["domains_by_tab"][d["name"]],
            "all_time": 4200 - i * 240, "gmail_query_all": d["qterm"],
        }
        for i, d in enumerate(DOMAIN_SERIES)
    ]
    labels.extend(
        {
            "name": s["name"], "group": "Purpose", "bg": s["color"], "dot": s["stroke"],
            "count_7d": sum(w11["signals_by_tab"][s["name"]].values()),
            "by_tab_7d": w11["signals_by_tab"][s["name"]],
            "all_time": 1180 - i * 95, "gmail_query_all": s["qterm"],
        }
        for i, s in enumerate(SIGNAL_SERIES[:8])
    )
    extra = (
        ("Auto-Starred", "Provenance", "#e7e7e7", "#464646", (0, 1, 1, 0, 3), 145, "LABEL_HIDE"),
        ("Paperless/Candidate", "Ingestion", "#2da2bb", "#1d7e94", (0, 6, 0, 0, 0), 92, None),
        ("Paperless/Queued", "Ingestion", "#7ec4cf", "#25879b", (0, 4, 0, 0, 0), 64, None),
        ("Paperless/Complete", "Ingestion", "#167a8f", "#0e5463", (0, 18, 0, 0, 0), 418, None),
    )
    for name, group, bg, dot, counts, all_time, vis in extra:
        by_tab = _tab_dict(counts)
        entry: dict[str, Any] = {
            "name": name, "group": group, "bg": bg, "dot": dot,
            "count_7d": sum(by_tab.values()), "by_tab_7d": by_tab,
            "all_time": all_time, "gmail_query_all": f'label:"{name}"',
        }
        if vis:
            entry["visibility"] = vis
        labels.append(entry)
    return labels


def _sankey_nodes() -> list[dict[str, Any]]:
    """Define the 28 nodes across 4 Sankey columns (Source, Axis 1, Axis 2, Axis 3)."""
    col0 = (
        ("src_shop", "shop.example \u00b7 catalog.example", "#e3d7ff", "#8b66db", "(from:shop.example OR from:catalog.example)", ["Seasonal circular", "Order #10482"]),
        ("src_dine", "bistro.example \u00b7 stream.example", "#83334c", "#83334c", "(from:bistro.example OR from:stream.example)", ["Table booking", "Monthly plan"]),
        ("src_fin", "bank.example \u00b7 card.example", "#076239", "#076239", "(from:bank.example OR from:card.example)", ["Statement ready", "Deposit alert"]),
        ("src_tech", "cloud.example \u00b7 git.example", "#4a86e8", "#2d68c8", "(from:cloud.example OR from:git.example)", ["CI build failed", "Usage digest"]),
        ("src_news", "news.example \u00b7 civic.example", "#a479e2", "#7d4ec4", "(from:news.example OR from:civic.example)", ["Morning briefing", "Council notice"]),
        ("src_fam", "family.example \u00b7 campus.example", "#f691b2", "#cc4b76", "(from:family.example OR from:campus.example)", ["Sunday dinner", "Course update"]),
        ("src_util", "utility.example \u00b7 clinic.example \u00b7 travel.example", "#16a765", "#16a765", "(from:utility.example OR from:clinic.example OR from:travel.example)", ["Utility bill", "Trip itinerary"]),
        ("src_uncat", "orders.bistro.example \u00b7 promo.catalog.example \u00b7 list.bikeclub.example", "#d97706", "#b45309", "has:nouserlabels after:2026/12/13 before:2026/12/20", ["Pickup receipt", "Ride invite"]),
    )
    col1 = tuple((f"tab_{m['id']}", m["tab"], m["color"], m["stroke"], f"category:{m['id']}", [f"{m['tab']} stream"]) for m in TABS_META)
    col2 = (
        ("dom_shop", "Shopping & Retail", "#e3d7ff", "#8b66db", 'label:"Shopping & Retail"', ["Store promos & orders"]),
        ("dom_dine", "Dining & Entertainment", "#83334c", "#83334c", 'label:"Dining & Entertainment"', ["Dining & streaming"]),
        ("dom_fin", "Finance & Insurance", "#076239", "#076239", 'label:"Finance & Insurance"', ["Bank statements"]),
        ("dom_tech", "Technology & Software", "#4a86e8", "#2d68c8", 'label:"Technology & Software"', ["Repos & alerts"]),
        ("dom_news", "News & Media", "#a479e2", "#7d4ec4", 'label:"News & Media"', ["Daily newsletters"]),
        ("dom_fam", "Personal & Family", "#f691b2", "#cc4b76", 'label:"Personal & Family"', ["Direct notes"]),
        ("dom_other", "Other Domains", "#16a765", "#16a765", '(label:"Work & Career" OR label:"Education" OR label:"Home & Utilities" OR label:"Health & Wellness" OR label:"Travel & Transit" OR label:"Government & Civic")', ["Work, utility & travel"]),
        ("dom_uncat", "Uncategorized", "#d97706", "#b45309", "has:nouserlabels", ["Awaiting approval"]),
    )
    col3 = (
        ("sig_promo", "Promotions Routed", "#64748b", "#475569", "category:promotions -has:nouserlabels", ["Routed circulars"]),
        ("sig_digest", "Digest", "#cccccc", "#737373", "label:Digest", ["Newsletter digests"]),
        ("sig_orders", "Orders", "#7a4706", "#5c3504", "label:Orders", ["Shipping & orders"]),
        ("sig_docs", "Receipts & Statements", "#a46a21", "#784c14", "(label:Receipts OR label:Statements)", ["Settled receipts & bills"]),
        ("sig_prot", "Protected Signals", "#0f766e", "#0d5f59", "(is:starred OR is:important)", ["Starred & important"]),
        ("sig_action", "Action & Security", "#fb4c2f", "#d9381e", "(label:Action-Review OR label:Action-Reminder OR label:Action-Event OR label:Security)", ["Action & security"]),
        ("sig_steer", "Steering Queue", "#d97706", "#b45309", "has:nouserlabels after:2026/12/13 before:2026/12/20", ["Pending steering"]),
    )
    return [
        {"id": nid, "label": label, "column": col_idx, "color": color, "stroke": stroke, "gmail_query": q, "sample_subjects": subs}
        for col_idx, group in enumerate((col0, col1, col2, col3))
        for nid, label, color, stroke, q, subs in group
    ]


def _build_sankey() -> dict[str, Any]:
    """Build 4-column Sankey graph with exact 540-message flow conservation per column."""
    nodes = _sankey_nodes()
    node_map = {n["id"]: n for n in nodes}
    src_clusters = (
        ("src_shop", (160, 42, 2, 0, 0), "Retail & orders"),
        ("src_dine", (74, 20, 4, 0, 0), "Dining & streaming"),
        ("src_fin", (2, 36, 0, 0, 2), "Banking & alerts"),
        ("src_tech", (8, 18, 2, 10, 2), "Cloud & repositories"),
        ("src_news", (30, 6, 7, 2, 0), "Briefings & civic"),
        ("src_fam", (6, 10, 16, 2, 16), "Family & campus"),
        ("src_util", (14, 29, 6, 2, 6), "Utility, clinic & travel"),
        ("src_uncat", (3, 2, 1, 0, 0), "New sender sample"),
    )
    dom_map = (
        ("dom_shop", ("Shopping & Retail",)), ("dom_dine", ("Dining & Entertainment",)),
        ("dom_fin", ("Finance & Insurance",)), ("dom_tech", ("Technology & Software",)),
        ("dom_news", ("News & Media",)), ("dom_fam", ("Personal & Family",)),
        ("dom_other", ("Work & Career", "Education", "Home & Utilities", "Health & Wellness", "Travel & Transit", "Government & Civic")),
    )
    col2_to_col3 = (
        ("dom_shop", "sig_promo", 97, "Promotions", "Promo archives"), ("dom_shop", "sig_digest", 58, "Promotions", "Weekly catalogs"),
        ("dom_shop", "sig_orders", 4, "Promotions", "Promo order alerts"), ("dom_shop", "sig_docs", 1, "Promotions", "Promo order receipt"),
        ("dom_shop", "sig_digest", 2, "Updates", "Catalog updates"), ("dom_shop", "sig_orders", 24, "Updates", "Order tracking"),
        ("dom_shop", "sig_docs", 16, "Updates", "Itemized receipts"), ("dom_shop", "sig_digest", 1, "Social", "Community catalogs"),
        ("dom_shop", "sig_action", 1, "Social", "Deal reminders"),
        ("dom_dine", "sig_promo", 54, "Promotions", "Menu promotions"), ("dom_dine", "sig_digest", 20, "Promotions", "Weekend listings"),
        ("dom_dine", "sig_orders", 8, "Updates", "Delivery tracking"), ("dom_dine", "sig_docs", 9, "Updates", "Dining receipts"),
        ("dom_dine", "sig_action", 3, "Updates", "Reservation events"), ("dom_dine", "sig_digest", 2, "Social", "Social dining digest"),
        ("dom_dine", "sig_action", 2, "Social", "Group reservations"),
        ("dom_fin", "sig_promo", 2, "Promotions", "Card & bank offers"), ("dom_fin", "sig_docs", 12, "Updates", "Bank statements"),
        ("dom_fin", "sig_prot", 12, "Updates", "Important alerts"), ("dom_fin", "sig_action", 12, "Updates", "Security & review"),
        ("dom_fin", "sig_prot", 2, "Primary", "Primary bank alerts"),
        ("dom_tech", "sig_promo", 6, "Promotions", "Cloud offers"), ("dom_tech", "sig_digest", 2, "Promotions", "Release newsletters"),
        ("dom_tech", "sig_digest", 4, "Updates", "Usage digests"), ("dom_tech", "sig_prot", 4, "Updates", "Starred threads"),
        ("dom_tech", "sig_action", 10, "Updates", "CI & security alerts"), ("dom_tech", "sig_action", 2, "Social", "Repo mentions"),
        ("dom_tech", "sig_digest", 10, "Forums", "Release digests"), ("dom_tech", "sig_prot", 2, "Primary", "Starred dev threads"),
        ("dom_news", "sig_promo", 6, "Promotions", "Promo editions"), ("dom_news", "sig_digest", 24, "Promotions", "Daily briefings"),
        ("dom_news", "sig_digest", 4, "Updates", "Account briefings"), ("dom_news", "sig_digest", 3, "Social", "Social briefings"),
        ("dom_news", "sig_digest", 2, "Forums", "Forum briefings"),
        ("dom_fam", "sig_promo", 1, "Promotions", "Shared event promo"), ("dom_fam", "sig_prot", 1, "Promotions", "Rescued family reply"),
        ("dom_fam", "sig_prot", 4, "Updates", "Starred updates"), ("dom_fam", "sig_prot", 8, "Social", "Starred family notes"),
        ("dom_fam", "sig_action", 6, "Social", "Event invitations"), ("dom_fam", "sig_prot", 11, "Primary", "Starred & important"),
        ("dom_fam", "sig_action", 3, "Primary", "Sunday dinner invites"),
        ("dom_other", "sig_promo", 10, "Promotions", "Partner promos"), ("dom_other", "sig_digest", 8, "Promotions", "Travel & civic digests"),
        ("dom_other", "sig_digest", 4, "Updates", "Work & civic digests"), ("dom_other", "sig_orders", 2, "Updates", "Supply orders"),
        ("dom_other", "sig_docs", 4, "Updates", "Utility statements"), ("dom_other", "sig_prot", 9, "Updates", "Protected work & clinic"),
        ("dom_other", "sig_action", 18, "Updates", "Reminders & reviews"), ("dom_other", "sig_digest", 2, "Social", "Community digests"),
        ("dom_other", "sig_prot", 4, "Social", "Important group threads"), ("dom_other", "sig_action", 6, "Social", "Civic reminders"),
        ("dom_other", "sig_prot", 2, "Forums", "Starred list threads"), ("dom_other", "sig_action", 2, "Forums", "List review threads"),
        ("dom_other", "sig_prot", 5, "Primary", "Protected work & clinic"), ("dom_other", "sig_action", 3, "Primary", "Spec sign-offs"),
    )
    specs: list[tuple[str, str, int, str, str]] = [
        (src, f"tab_{TAB_ORDER[i].lower()}", cnt, TAB_ORDER[i], subj)
        for src, counts, subj in src_clusters for i, cnt in enumerate(counts) if cnt > 0
    ]
    for dom_id, macros in dom_map:
        for i, tab in enumerate(TAB_ORDER):
            val = sum(W11_DOMAINS[m][i] for m in macros)
            if val > 0:
                specs.append((f"tab_{tab.lower()}", dom_id, val, tab, f"{node_map[dom_id]['label']} ({tab})"))
    for i, val in enumerate(UNCAT_BY_WEEK[-1]):
        if val > 0:
            specs.append((f"tab_{TAB_ORDER[i].lower()}", "dom_uncat", val, TAB_ORDER[i], f"Uncategorized ({TAB_ORDER[i]})"))
    specs.extend(col2_to_col3)
    for i, val in enumerate(UNCAT_BY_WEEK[-1]):
        if val > 0:
            specs.append(("dom_uncat", "sig_steer", val, TAB_ORDER[i], f"Pending steering ({TAB_ORDER[i]})"))
    links = []
    for s, t, v, tab, subj in specs:
        sq, tq = node_map[s]["gmail_query"], node_map[t]["gmail_query"]
        q = tq if (s, t) == ("dom_uncat", "sig_steer") else f"{sq} {tq}"
        links.append({"source": s, "target": t, "value": v, "tab": tab, "gmail_query": q, "sample_subjects": [subj]})
    return {"nodes": nodes, "links": links}


def _build_chord(weeks: list[dict[str, Any]]) -> dict[str, Any]:
    """Build 3-sector Trifecta Chord data with exact Week 11 category, macro, and signal parity."""
    w11 = weeks[-1]
    total_all, cat_total = w11["total"], w11["cat_total"]
    categories = [
        {
            "name": m["tab"], "color": m["color"], "stroke": m["stroke"],
            "total_7d": w11["cat_by_tab"][m["tab"]] + w11["uncat_by_tab"][m["tab"]],
            "cat_7d": w11["cat_by_tab"][m["tab"]],
            "share_pct": round((w11["cat_by_tab"][m["tab"]] + w11["uncat_by_tab"][m["tab"]]) / total_all * 100, 1),
            "gmail_query": f"category:{m['id']} after:{w11['after']} before:{w11['before']} -in:sent -in:chat",
        }
        for m in TABS_META
    ]
    macros = [
        {
            "name": d["name"], "color": d["color"], "stroke": d["stroke"],
            "count_7d": sum(w11["domains_by_tab"][d["name"]].values()),
            "share_pct": round(sum(w11["domains_by_tab"][d["name"]].values()) / cat_total * 100, 1),
            "by_tab": w11["domains_by_tab"][d["name"]], "gmail_query": d["qterm"],
        }
        for d in DOMAIN_SERIES
    ]
    matrix = [
        {"macro": macro, "pill": pill, "count": sum(tb.values()), "tab_breakdown": tb, "sample_subjects": [subj]}
        for macro, pill, tb, subj in CHORD_MATRIX_SPECS
    ]
    return {"categories": categories, "macros": macros, "pills": [dict(sig) for sig in SIGNAL_SERIES], "matrix": matrix}


def _build_steering() -> tuple[list[dict[str, Any]], list[dict[str, str]]]:
    """Build the 3 steering queue candidates and 4 resolved split-tab entries."""
    queue = [
        {
            "rank": 1, "sender": "New Bistro Marketplace", "domain": "orders.bistro.example",
            "count": 3, "unit": "threads", "tabs": ["Updates"], "action_type": "label_and_paperless",
            "proposed_primary": "Dining & Entertainment", "proposed_secondary": ["Receipts", "Paperless/Candidate"],
            "dot": "#83334c", "bg": "#83334c", "gmail_query": "from:orders.bistro.example",
            "note": "Recurring itemized pickup receipts; approve to route into Dining & Entertainment + Receipts and enroll in Paperless/Candidate trial.",
            "actions": ["Approve", "Move", "Hold"],
        },
        {
            "rank": 2, "sender": "Autumn Catalog Outlet", "domain": "promo.catalog.example",
            "count": 14, "unit": "threads (90d)", "tabs": ["Promotions"], "action_type": "eligible_unsub_trash",
            "proposed_primary": "Unsubscribe + Trash", "proposed_secondary": ["eligible_unsub_trash"],
            "dot": "#059669", "bg": "#ecfdf5", "gmail_query": "from:promo.catalog.example category:promotions",
            "note": "90+ day zero-engagement promo sender (0 orders, 0 replies, 0 opens); RFC 8058 AUTOMATIC unsubscribe verified.",
            "actions": ["Approve", "Move", "Hold"],
        },
        {
            "rank": 3, "sender": "Neighborhood Bike Club", "domain": "list.bikeclub.example",
            "count": 4, "unit": "threads", "tabs": ["Social", "Primary"], "action_type": "split_tab_review",
            "proposed_primary": "Personal & Family", "proposed_secondary": ["Split-Tab", "Action-Event"],
            "dot": "#f691b2", "bg": "#f691b2", "gmail_query": "from:list.bikeclub.example",
            "note": "Split-tab thread: route ride announcements to Personal & Family + Action-Event while preserving calendar invites in Primary.",
            "actions": ["Approve", "Move", "Hold"],
        },
    ]
    cleaned = [
        {"sender": "Northwind Bank", "domain": "statements.bank.example", "label": "Finance & Insurance", "signal": "Statements", "tab": "Updates", "gmail_query": "from:statements.bank.example"},
        {"sender": "Oak Valley Utility", "domain": "billing.utility.example", "label": "Home & Utilities", "signal": "Statements", "tab": "Updates", "gmail_query": "from:billing.utility.example"},
        {"sender": "Harbor Market", "domain": "orders.shop.example", "label": "Shopping & Retail", "signal": "Orders", "tab": "Updates", "gmail_query": "from:orders.shop.example"},
        {"sender": "Pinewood Clinic", "domain": "portal.clinic.example", "label": "Health & Wellness", "signal": "Action-Reminder", "tab": "Updates", "gmail_query": "from:portal.clinic.example"},
    ]
    return queue, cleaned


def _validate_payload(payload: dict[str, Any]) -> None:
    """Verify exact mathematical invariants for Week 11, Sankey flow, and Chord parity."""
    w11 = payload["weeks"][-1]
    assert w11["total"] == 540, f"Week 11 total mismatch: {w11['total']}"
    for tab in TAB_ORDER:
        dom_sum = sum(w11["domains_by_tab"][m["name"]][tab] for m in DOMAIN_SERIES)
        assert dom_sum == w11["cat_by_tab"][tab], f"Domain sum mismatch on {tab}"
    nodes_by_id = {n["id"]: n for n in payload["sankey"]["nodes"]}
    tabs_by_name = {t["tab"]: t for t in payload["tabs"]}
    all_links = payload["sankey"]["links"]
    for tab in ("ALL", *TAB_ORDER):
        tab_links = all_links if tab == "ALL" else [lk for lk in all_links if lk["tab"] == tab]
        expected_tot = 540 if tab == "ALL" else tabs_by_name[tab]["total_7d"]
        for col in range(3):
            col_sum = sum(lk["value"] for lk in tab_links if nodes_by_id[lk["source"]]["column"] == col)
            assert col_sum == expected_tot, f"Sankey [{tab}] col {col}->{col + 1} sum mismatch: {col_sum} != {expected_tot}"
        for nid, node in nodes_by_id.items():
            if node["column"] in (1, 2):
                inc = sum(lk["value"] for lk in tab_links if lk["target"] == nid)
                out = sum(lk["value"] for lk in tab_links if lk["source"] == nid)
                assert inc == out, f"Sankey [{tab}] conservation violated on {nid}: {inc} != {out}"
    for lk in all_links:
        assert "has:nouserlabels has:nouserlabels" not in lk["gmail_query"], f"Duplicate token in {lk['gmail_query']}"
    assert sum(c["total_7d"] for c in payload["chord"]["categories"]) == 540
    assert sum(m["count_7d"] for m in payload["chord"]["macros"]) == 534
    assert len(payload["labels"]) == 24 and len(payload["steering_queue"]) == 3 and len(payload["split_tab_cleaned"]) == 4


def build_sample_payload() -> dict[str, Any]:
    """Assemble and validate the complete synthetic Quiet UI v3.5.1 sample payload."""
    weeks = _build_weeks()
    steering_queue, split_tab_cleaned = _build_steering()
    payload: dict[str, Any] = {
        "version": PAYLOAD_VERSION, "schema_version": SCHEMA_VERSION, "generated_at": GENERATED_AT,
        "report_meta": {
            "title": "Nexus-Lite \u00b7 Weekly Outcomes & Steering Report (Sample)",
            "generated_at": GENERATED_AT, "default_horizon": "12w",
            "all_time_categorized": 18420, "active_filters": 148, "active_labels": 24, "gray_zone_count": 6,
            "axis_legend_footnote": "Normalized baseline shares shown for earlier weeks awaiting full History rollups; weekly rollups append from Dec 13\u201319 forward.",
        },
        "kpi_posture": {
            "volume_7d": 540, "filter_hit_rate_active_pct": 94.1, "filter_hit_rate_projected_pct": 98.9,
            "gray_zone_count": 6, "gray_zone_pct": 1.1, "protected_signals_count": 64,
            "protected_starred_7d": 28, "protected_important_7d": 36,
            "split_tab_review_count": 1, "split_tab_cleaned_count": 4, "unread_backlog_14d": 47,
        },
        "axis1_series": [dict(item) for item in AXIS1_SERIES],
        "horizons": _build_horizons(weeks), "tabs": _build_tabs(weeks), "weeks": weeks,
        "domain_series": [dict(item) for item in DOMAIN_SERIES], "signal_series": [dict(item) for item in SIGNAL_SERIES],
        "labels": _build_labels(weeks), "sankey": _build_sankey(), "chord": _build_chord(weeks),
        "steering_queue": steering_queue, "split_tab_cleaned": split_tab_cleaned,
    }
    _validate_payload(payload)
    return payload


def main() -> int:
    """Write the validated sample payload to release/examples/sample-data.json."""
    out_path = Path(__file__).resolve().parent.parent.parent / "release" / "examples" / "sample-data.json"
    payload = build_sample_payload()
    out_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {out_path} ({len(payload['weeks'])} weeks, {len(payload['labels'])} labels)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
