"""Unit and parity tests for the Hybrid v3.5.1 Quiet UI sample report."""

from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
import unittest
from html.parser import HTMLParser
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = REPO_ROOT / "scripts"
SAMPLE_DATA_PATH = REPO_ROOT / "release/examples/sample-data.json"
SAMPLE_HTML_PATH = REPO_ROOT / "release/examples/example-report-v1.0.0.html"
BUILDER_PATH = SCRIPTS_DIR / "build_sample_report.py"

EXPECTED_TABS: tuple[str, ...] = ("ALL", "Promotions", "Updates", "Social", "Forums", "Primary")
EXPECTED_CSS_VARS: tuple[tuple[str, str], ...] = (
    ("--bg", "#ffffff"),
    ("--surface", "#fafafa"),
    ("--ink", "#111827"),
    ("--ink-2", "#374151"),
    ("--ink-muted", "#6b7280"),
    ("--ink-faint", "#9ca3af"),
    ("--rule", "#e5e7eb"),
    ("--rule-soft", "#f3f4f6"),
    ("--cat", "#334155"),
    ("--uncat", "#d97706"),
    ("--sans", "-apple-system"),
    ("--mono", "ui-monospace"),
)


class _Node:
    def __init__(self, tag: str, attrs: dict[str, str]) -> None:
        self.tag = tag
        self.attrs = attrs
        self.children: list[_Node] = []
        self.text_parts: list[str] = []

    def text(self) -> str:
        out = list(self.text_parts)
        for ch in self.children:
            out.append(ch.text())
        return "".join(out)

    def classes(self) -> set[str]:
        return set(self.attrs.get("class", "").split())


class _DOMParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.root = _Node("root", {})
        self._stack: list[_Node] = [self.root]
        self._void = {"meta", "link", "input", "br", "hr", "img"}

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        node = _Node(tag, {k: (v or "") for k, v in attrs})
        self._stack[-1].children.append(node)
        if tag not in self._void:
            self._stack.append(node)

    def handle_endtag(self, tag: str) -> None:
        for idx in range(len(self._stack) - 1, 0, -1):
            if self._stack[idx].tag == tag:
                del self._stack[idx:]
                break

    def handle_data(self, data: str) -> None:
        self._stack[-1].text_parts.append(data)


def _walk(node: _Node):
    yield node
    for ch in node.children:
        yield from _walk(ch)


def _by_id(root: _Node, elem_id: str) -> _Node:
    for n in _walk(root):
        if n.attrs.get("id") == elem_id:
            return n
    raise AssertionError(f"Missing element with id={elem_id!r}")


def _by_class(root: _Node, cls: str) -> list[_Node]:
    return [n for n in _walk(root) if cls in n.classes()]


def _has_unparenthesized_or(query: str) -> bool:
    """Return True if query contains top-level OR outside parentheses or unbalanced parens."""
    depth, in_quotes, i, n = 0, False, 0, len(query)
    while i < n:
        ch = query[i]
        if ch == '"' and (i == 0 or query[i - 1] != "\\"):
            in_quotes = not in_quotes
        elif not in_quotes:
            if ch == "(":
                depth += 1
            elif ch == ")":
                depth -= 1
                if depth < 0:
                    return True
            elif depth == 0 and query[i : i + 2] == "OR" and (i == 0 or query[i - 1].isspace()) and (i + 2 == n or query[i + 2].isspace()):
                return True
        i += 1
    return depth != 0


class HybridReportTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.html_text = SAMPLE_HTML_PATH.read_text(encoding="utf-8")
        cls.data_json = json.loads(SAMPLE_DATA_PATH.read_text(encoding="utf-8"))
        parser = _DOMParser()
        parser.feed(cls.html_text)
        cls.dom = parser.root

    def test_builder_check_matches_disk(self) -> None:
        res = subprocess.run(
            [sys.executable, str(BUILDER_PATH), "--check"],
            cwd=str(REPO_ROOT),
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(res.returncode, 0, msg=res.stderr or res.stdout)

    def test_title_utf8_and_zero_external_deps(self) -> None:
        m = re.search(r"<title>(.*?)</title>", self.html_text, re.DOTALL)
        self.assertIsNotNone(m)
        raw_title = m.group(1)
        self.assertIn("·", raw_title)
        self.assertIn("&", raw_title)
        self.assertNotIn("&middot;", raw_title)
        self.assertNotIn("&amp;", raw_title)
        for node in _walk(self.dom):
            if node.tag == "link":
                href = node.attrs.get("href", "")
                self.assertNotIn("http://", href)
                self.assertNotIn("https://", href)
                self.assertFalse(href.startswith("//"))
                self.assertNotEqual(node.attrs.get("rel", "").lower(), "stylesheet")
            if node.tag == "script":
                self.assertNotIn("src", node.attrs)

    def test_quiet_ui_12_variables(self) -> None:
        style_node = next(n for n in _walk(self.dom) if n.tag == "style")
        css = style_node.text()
        for var_name, expected_val in EXPECTED_CSS_VARS:
            pattern = rf"{re.escape(var_name)}\s*:\s*[^;]*{re.escape(expected_val)}"
            self.assertRegex(css, pattern, f"Missing CSS variable {var_name}: {expected_val}")

    def test_single_source_json_and_ssr_parity(self) -> None:
        data_node = _by_id(self.dom, "nexus-report-data")
        embedded = json.loads(data_node.text())
        self.assertEqual(embedded["schema_version"], "3.5.1-hybrid-quiet-trifecta")
        self.assertEqual(embedded["version"], "1.0.0")
        kpi = embedded["kpi_posture"]
        hz_map = {h["id"]: h for h in embedded["horizons"]}
        default_hz = hz_map[embedded["report_meta"]["default_horizon"]]
        self.assertIn(default_hz["range"], _by_id(self.dom, "nx-range-label").text())
        self.assertIn(str(kpi["volume_7d"]), _by_id(self.dom, "nx-hdr-total").text())
        self.assertIn(str(kpi["gray_zone_count"]), _by_id(self.dom, "nx-hdr-gray").text())
        self.assertIn(str(len(embedded["steering_queue"])), _by_id(self.dom, "nx-hdr-queue").text())

        self.assertEqual(_by_id(self.dom, "nx-kpi-vol").text().strip(), str(kpi["volume_7d"]))
        self.assertEqual(
            _by_id(self.dom, "nx-kpi-hit").text().strip(),
            f"{kpi['filter_hit_rate_active_pct']:.1f}% → {kpi['filter_hit_rate_projected_pct']:.1f}%",
        )
        self.assertEqual(_by_id(self.dom, "nx-kpi-gray").text().strip(), str(kpi["gray_zone_count"]))
        self.assertEqual(_by_id(self.dom, "nx-kpi-prot").text().strip(), str(kpi["protected_signals_count"]))
        self.assertEqual(
            _by_id(self.dom, "nx-kpi-split").text().strip(),
            f"{kpi['split_tab_review_count']} review · {kpi['split_tab_cleaned_count']} cleaned",
        )
        self.assertEqual(_by_id(self.dom, "nx-kpi-unread").text().strip(), str(kpi["unread_backlog_14d"]))

        expected_counts = [kpi["volume_7d"]] + [t["total_7d"] for t in embedded["tabs"]]
        pill_counts = [int(_by_class(p, "nx-tab-count")[0].text().strip()) for p in _by_class(self.dom, "nx-tab-pill")]
        self.assertEqual(pill_counts, expected_counts)

        sankey_wrap = _by_id(self.dom, "nx-sankey-wrap")
        all_pane = next(n for n in _walk(sankey_wrap) if n.attrs.get("data-tab-pane") == "ALL")
        col_sums = {0: 0, 1: 0, 2: 0, 3: 0}
        for node in _by_class(all_pane, "nx-sk-node"):
            col_sums[int(node.attrs["data-col"])] += int(node.attrs["data-val"])
        self.assertEqual(col_sums, {0: 540, 1: 540, 2: 540, 3: 540})

    def test_single_row_toolbar_and_no_layout_switcher(self) -> None:
        toolbar = _by_class(self.dom, "nx-toolbar")
        self.assertEqual(len(toolbar), 1)
        toolbar_text = toolbar[0].text()
        self.assertNotIn("Stacked", toolbar_text)
        self.assertNotIn("Side-by-Side", toolbar_text)
        self.assertEqual(len(_by_class(toolbar[0], "nx-tab-pill")), 6)
        hz_btns = _by_class(toolbar[0], "nx-hz-btn")
        self.assertEqual([b.attrs.get("data-horizon") for b in hz_btns], ["12w", "30d", "7d"])

    def test_28_unified_legend_pills_and_12_weeks(self) -> None:
        all_pills = _by_class(self.dom, "nx-leg-pill")
        self.assertEqual(len(all_pills), 28)
        self.assertEqual(len(_by_class(_by_id(self.dom, "nx-td-leg-1"), "nx-leg-pill")), 6)
        self.assertEqual(len(_by_class(_by_id(self.dom, "nx-td-leg-2"), "nx-leg-pill")), 12)
        leg3_pills = _by_class(_by_id(self.dom, "nx-td-leg-3"), "nx-leg-pill")
        self.assertEqual(len(leg3_pills), 10)
        leg3_names = {p.attrs.get("data-series") for p in leg3_pills}
        self.assertIn("Receipts", leg3_names)
        self.assertIn("Statements", leg3_names)

        td_wrap = _by_id(self.dom, "nx-td-container")
        first_svg = next(n for n in _walk(td_wrap) if n.tag == "svg")
        all_pane = next(n for n in _walk(first_svg) if n.attrs.get("data-tab-pane") == "ALL")
        xlabels = [n.attrs.get("data-label", "") for n in _by_class(all_pane, "nx-td-xdate")]
        self.assertEqual(len(xlabels), 12)
        self.assertEqual(len(set(xlabels)), 12)
        self.assertEqual(xlabels[0], "Sep 27–Oct 3")
        self.assertEqual(xlabels[-1], "Dec 13–19")
        for lbl in xlabels:
            self.assertNotRegex(lbl, r"^W\d+$")

    def test_drive_nojs_parity_scoping(self) -> None:
        svgs = [n for n in _walk(self.dom) if n.tag == "svg"]
        self.assertEqual(len(svgs), 5)
        for svg in svgs:
            panes = [n.attrs.get("data-tab-pane") for n in _walk(svg) if "data-tab-pane" in n.attrs]
            self.assertEqual(tuple(panes), EXPECTED_TABS)

        css = next(n for n in _walk(self.dom) if n.tag == "style").text()
        css_clean = re.sub(r"/\*.*?\*/", "", css, flags=re.DOTALL)
        for block in css_clean.split("}"):
            if "{" not in block:
                continue
            selectors = block.split("{", 1)[0]
            for sel in selectors.split(","):
                if ":checked" in sel:
                    self.assertIn("html.no-js", sel, f"Unscoped :checked selector: {sel.strip()}")

    def test_steering_queue_3_rows_and_cleaned_strip(self) -> None:
        rows = _by_class(self.dom, "nx-steer-item")
        self.assertEqual(len(rows), 3)
        for row in rows:
            self.assertEqual(len(_by_class(row, "nx-steer-subtable")), 1)
            btns = _by_class(row, "nx-dec-btn")
            self.assertEqual([b.attrs.get("data-action") for b in btns], ["approve", "move", "hold"])
            for b in btns:
                self.assertEqual(b.attrs.get("aria-pressed"), "false")
        self.assertEqual(len(_by_class(_by_id(self.dom, "nx-steering-section"), "nx-cnt-pill")), 4)
        self.assertEqual(_by_id(self.dom, "nx-copy-reply-btn").text().strip(), "Copy Reply")
        cleaned = _by_id(self.dom, "nx-cleaned-list")
        self.assertEqual(len(_by_class(cleaned, "nx-open-gmail")), 4)

    def test_inline_js_passes_node_check(self) -> None:
        js_scripts = [
            n.text()
            for n in _walk(self.dom)
            if n.tag == "script" and n.attrs.get("type") != "application/json"
        ]
        self.assertEqual(len(js_scripts), 1)
        with tempfile.NamedTemporaryFile("w", suffix=".js", encoding="utf-8", delete=False) as tf:
            tf.write(js_scripts[0])
            tmp_path = Path(tf.name)
        try:
            res = subprocess.run(["node", "--check", str(tmp_path)], capture_output=True, text=True, check=False)
            self.assertEqual(res.returncode, 0, msg=res.stderr or res.stdout)
        finally:
            tmp_path.unlink(missing_ok=True)

    def test_sample_data_zero_pii_and_example_domains(self) -> None:
        domain_re = re.compile(r"(?<![A-Za-z0-9._-])(?:[A-Za-z0-9-]+@)?(?:[A-Za-z0-9-]+\.)+[A-Za-z]{2,}(?![A-Za-z0-9_-])")

        def _walk_json(obj: object) -> None:
            if isinstance(obj, dict):
                for v in obj.values():
                    _walk_json(v)
            elif isinstance(obj, list):
                for v in obj:
                    _walk_json(v)
            elif isinstance(obj, str):
                for tok in domain_re.findall(obj):
                    self.assertTrue(tok.lower().endswith(".example"), f"Non-.example domain/email token: {tok!r}")

        _walk_json(self.data_json)

    def test_per_tab_sankey_conservation(self) -> None:
        tab_totals = {"ALL": self.data_json["kpi_posture"]["volume_7d"], **{t["tab"]: t["total_7d"] for t in self.data_json["tabs"]}}
        nodes_by_id = {n["id"]: n for n in self.data_json["sankey"]["nodes"]}
        all_links = self.data_json["sankey"]["links"]
        sankey_wrap = _by_id(self.dom, "nx-sankey-wrap")
        for tab in EXPECTED_TABS:
            links = all_links if tab == "ALL" else [lk for lk in all_links if lk.get("tab") == tab]
            col2_to_3 = sum(lk["value"] for lk in links if nodes_by_id[lk["source"]]["column"] == 2 and nodes_by_id[lk["target"]]["column"] == 3)
            self.assertEqual(col2_to_3, tab_totals[tab], f"JSON Sankey [{tab}] col2->3 mismatch")
            for nid, node in nodes_by_id.items():
                if node["column"] in (1, 2):
                    inc = sum(lk["value"] for lk in links if lk["target"] == nid)
                    out = sum(lk["value"] for lk in links if lk["source"] == nid)
                    self.assertEqual(inc, out, f"JSON Sankey [{tab}] conservation violated on {nid}: {inc} != {out}")
            pane = next(n for n in _walk(sankey_wrap) if n.attrs.get("data-tab-pane") == tab)
            pane_nodes = {n.attrs["data-node-id"]: (int(n.attrs["data-col"]), int(n.attrs["data-val"])) for n in _by_class(pane, "nx-sk-node")}
            inc_svg: dict[str, int] = {}
            out_svg: dict[str, int] = {}
            svg_col2_to_3 = 0
            for lnk in _by_class(pane, "nx-sk-link"):
                src, tgt, val = lnk.attrs["data-src"], lnk.attrs["data-tgt"], int(lnk.attrs["data-val"])
                out_svg[src] = out_svg.get(src, 0) + val
                inc_svg[tgt] = inc_svg.get(tgt, 0) + val
                if pane_nodes[src][0] == 2 and pane_nodes[tgt][0] == 3:
                    svg_col2_to_3 += val
            self.assertEqual(svg_col2_to_3, tab_totals[tab], f"SVG Sankey [{tab}] col2->3 mismatch")
            for nid, (col, val) in pane_nodes.items():
                if col in (1, 2):
                    self.assertEqual(inc_svg.get(nid, 0), out_svg.get(nid, 0), f"SVG Sankey [{tab}] conservation violated on {nid}")
                    self.assertEqual(inc_svg.get(nid, 0), val, f"SVG Sankey [{tab}] node val mismatch on {nid}")

    def test_sankey_queries_parenthesized_and_deduplicated(self) -> None:
        for node in self.data_json["sankey"]["nodes"]:
            q = node["gmail_query"]
            self.assertFalse(_has_unparenthesized_or(q), f"Unparenthesized OR in node {node['id']}: {q!r}")
            self.assertNotIn("has:nouserlabels has:nouserlabels", q)
        for lk in self.data_json["sankey"]["links"]:
            q = lk["gmail_query"]
            self.assertFalse(_has_unparenthesized_or(q), f"Unparenthesized OR in link {lk['source']}->{lk['target']}: {q!r}")
            self.assertNotIn("has:nouserlabels has:nouserlabels", q)
        sankey_wrap = _by_id(self.dom, "nx-sankey-wrap")
        for el in _by_class(sankey_wrap, "nx-sk-link") + _by_class(sankey_wrap, "nx-sk-node"):
            q = el.attrs.get("data-query", "")
            self.assertFalse(_has_unparenthesized_or(q), f"Unparenthesized OR in SVG element: {q!r}")
            self.assertNotIn("has:nouserlabels has:nouserlabels", q)

    def test_no_aria_selected_on_tab_labels(self) -> None:
        js_scripts = [
            n.text()
            for n in _walk(self.dom)
            if n.tag == "script" and n.attrs.get("type") != "application/json"
        ]
        self.assertEqual(len(js_scripts), 1)
        self.assertNotIn("aria-selected", js_scripts[0])
        for node in _walk(self.dom):
            if node.tag == "label":
                self.assertNotIn("aria-selected", node.attrs)


if __name__ == "__main__":
    unittest.main()
