"""Wave 4 plain-English copy and reference-boundary checks for staged site and README."""

from __future__ import annotations

import json
import re
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = REPO_ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import stage_pages  # noqa: E402

SKILL_URLS = (
    "https://projects.oaworkbench.org/gemini-gmail-skill/release/skills/nexus-email-triage.md",
    "https://projects.oaworkbench.org/gemini-gmail-skill/release/skills/nexus-inbox-hygiene.md",
    "https://projects.oaworkbench.org/gemini-gmail-skill/release/skills/nexus-weekly-report.md",
    "https://projects.oaworkbench.org/gemini-gmail-skill/release/skills/nexus-filter-compiler.md",
)

FORBIDDEN_PATTERNS = (
    re.compile(r"\bgemini agent\b", re.IGNORECASE),
    re.compile(r"\bwatch-only\b", re.IGNORECASE),
    re.compile(r"\borthogonal\b", re.IGNORECASE),
    re.compile(r"\btier a\b", re.IGNORECASE),
    re.compile(r"\btier b\b", re.IGNORECASE),
    re.compile(r"\bcfg-cursor\b", re.IGNORECASE),
    re.compile(r"\beligible_unsub_trash\b", re.IGNORECASE),
    re.compile(r"\beligible_trash_no_click\b", re.IGNORECASE),
    re.compile(r"\bexempt_engaged\b", re.IGNORECASE),
    re.compile(r"\bprotected_do_not_delete\b", re.IGNORECASE),
    re.compile(r"\bsummary_only\b", re.IGNORECASE),
    re.compile(r"\brfc 8058\b", re.IGNORECASE),
    re.compile(r"older_than:30d", re.IGNORECASE),
    re.compile(r"\bcategory_promotions\b", re.IGNORECASE),
    re.compile(r"\bwf-0[1-4]\b", re.IGNORECASE),
    re.compile(r"\bbin-packed\b", re.IGNORECASE),
    re.compile(r"quiet ui v3\.3", re.IGNORECASE),
    re.compile(r"\bdrive no-js\b", re.IGNORECASE),
    re.compile(r"\bsankey\b", re.IGNORECASE),
    re.compile(r"\bchord\b", re.IGNORECASE),
    re.compile(r"draft 2020-12", re.IGNORECASE),
)

JUMP_PILL_TOKENS = (
    "1",
    "Daily Triage",
    "2",
    "Receipts &amp; Mailing Lists",
    "3",
    "Weekly Summary",
    "4",
    "Built-In Gmail Filters",
)


DIALOG_RE = re.compile(
    r'<dialog\b[^>]*\bid=["\']docsTocDialog["\'][^>]*>.*?</dialog>',
    re.DOTALL,
)


class SiteCopyTests(unittest.TestCase):
    """Verify Wave 4 plain-English copy contracts across staged pages, docs, and README."""

    @classmethod
    def setUpClass(cls) -> None:
        cls._tmp = tempfile.TemporaryDirectory()
        cls.site_dir = Path(cls._tmp.name) / "site"
        stage_pages.stage_site(REPO_ROOT.resolve(), cls.site_dir)

        cls.index_html = (cls.site_dir / "index.html").read_text(encoding="utf-8")
        cls.demo_html = (cls.site_dir / "demo" / "index.html").read_text(encoding="utf-8")
        docs_html = (cls.site_dir / "docs" / "index.html").read_text(encoding="utf-8")
        cls.docs_ch1_to_5, docs_tail = docs_html.split('id="reference-index"', 1)
        cls.docs_dialog_match = DIALOG_RE.search(docs_tail)
        if cls.docs_dialog_match:
            cls.docs_ch6 = docs_tail[: cls.docs_dialog_match.start()]
            cls.docs_dialog = cls.docs_dialog_match.group(0)
            cls.docs_footer = docs_tail[cls.docs_dialog_match.end() :]
        else:
            cls.docs_ch6, cls.docs_dialog, cls.docs_footer = docs_tail, "", ""

        cls.readme_text = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
        cls.readme_everyday, cls.readme_details_count = re.subn(
            r"<details>.*?</details>", "", cls.readme_text, flags=re.DOTALL
        )
        cls.search_items = json.loads((cls.site_dir / "search-index.json").read_text(encoding="utf-8"))["items"]
        cls.llms_txt = (cls.site_dir / "llms.txt").read_text(encoding="utf-8")

    @classmethod
    def tearDownClass(cls) -> None:
        cls._tmp.cleanup()

    def _assert_no_forbidden(self, label: str, text: str) -> None:
        hits = [pat.pattern for pat in FORBIDDEN_PATTERNS if pat.search(text)]
        self.assertEqual(hits, [], f"{label} contains forbidden jargon: {hits}")

    def test_everyday_surfaces_have_zero_forbidden_jargon(self) -> None:
        self.assertIsNotNone(self.docs_dialog_match, 'Missing <dialog id="docsTocDialog"> in docs/docs/index.html')
        self.assertEqual(self.readme_details_count, 1, "Expected collapsed <details> block in README.md")
        surfaces = {
            "index.html": self.index_html,
            "demo/index.html": self.demo_html,
            "docs_ch1_to_5": self.docs_ch1_to_5,
            "docsTocDialog": self.docs_dialog,
            "docs_footer": self.docs_footer,
            "README.md everyday": self.readme_everyday,
        }
        for label, text in surfaces.items():
            with self.subTest(surface=label):
                self._assert_no_forbidden(label, text)

    def test_verify_manifest_isolated_to_docs_chapter_06(self) -> None:
        self.assertNotIn("verify_manifest.py", self.index_html)
        self.assertNotIn("verify_manifest.py", self.docs_ch1_to_5)
        self.assertIn("verify_manifest.py", self.docs_ch6)
        setup_items = [item for item in self.search_items if item.get("id") == "gmail-skill-setup"]
        self.assertEqual(len(setup_items), 1)
        self.assertNotIn("verify_manifest.py", json.dumps(setup_items[0]))

    def test_public_skill_urls_present_across_entry_surfaces(self) -> None:
        targets = {"index.html": self.index_html, "docs_ch1_to_5": self.docs_ch1_to_5, "README.md": self.readme_text}
        for label, text in targets.items():
            for url in SKILL_URLS:
                with self.subTest(surface=label, url=url):
                    self.assertIn(url, text)

    def test_overview_uses_numbered_jump_pills_without_cli_cursor(self) -> None:
        self.assertNotIn("cmd-caret", self.index_html)
        self.assertNotIn("cmd-cursor", self.index_html)
        strip = self.index_html
        if 'class="hero-cmd-strip"' in strip and 'class="hero-cta-row"' in strip:
            strip = strip.split('class="hero-cmd-strip"', 1)[1].split('class="hero-cta-row"', 1)[0]
        for token in JUMP_PILL_TOKENS:
            with self.subTest(token=token):
                self.assertIn(token, strip)

    def test_index_metadata_and_glossary_copy(self) -> None:
        title_match = re.search(r"<title>(.*?)</title>", self.index_html, re.DOTALL | re.IGNORECASE)
        self.assertIsNotNone(title_match)
        self.assertIn("Built for Gemini", title_match.group(1))
        meta_match = re.search(r'<meta\b[^>]*\bname=["\']description["\'][^>]*>', self.index_html, re.IGNORECASE)
        self.assertIsNotNone(meta_match)
        content_match = re.search(r'\bcontent=["\']([^"\']*)["\']', meta_match.group(0), re.IGNORECASE)
        self.assertIsNotNone(content_match)
        self.assertIn("Built for Gemini", content_match.group(1))
        self.assertIn("everyday definitions glossary.", self.index_html)

    def test_demo_mentions_nexus_lite_and_fictional_data(self) -> None:
        self.assertIn("Nexus-Lite", self.demo_html)
        self.assertRegex(self.demo_html, re.compile(r"\bfictional\b", re.IGNORECASE))

    def test_readme_copy_contracts(self) -> None:
        self.assertIn("## Common Terms & Everyday Definitions", self.readme_text.splitlines())
        self.assertNotIn("## Common Terms (", self.readme_text)
        self.assertNotIn("Urgent or Waiting", self.readme_text)
        prompt1_match = re.search(r"### Prompt 1\b.*?(?=### Prompt 2\b)", self.readme_text, re.DOTALL)
        self.assertIsNotNone(prompt1_match)
        prompt1_text = prompt1_match.group(0)
        for url in SKILL_URLS:
            with self.subTest(url=url):
                self.assertIn(url, prompt1_text)

    def test_search_index_copy_contracts(self) -> None:
        self.assertEqual(len(self.search_items), 26)
        self.assertTrue(any(item.get("title") == "Key Files & Release Bundle" for item in self.search_items))
        serialized = json.dumps(self.search_items)
        self.assertNotRegex(serialized, re.compile(r"\bgemini agent\b", re.IGNORECASE))
        self.assertNotRegex(serialized, re.compile(r"\bwatch-only\b", re.IGNORECASE))
        for item in self.search_items:
            item_id = item.get("id", "<unknown>")
            self._assert_no_forbidden(f"search-index:{item_id}:title", item.get("title", ""))
            self._assert_no_forbidden(f"search-index:{item_id}:summary", item.get("summary", ""))
            keywords_text = " ".join(str(kw) for kw in item.get("keywords", []))
            self._assert_no_forbidden(f"search-index:{item_id}:keywords", keywords_text)

    def test_llms_txt_copy_contracts(self) -> None:
        self.assertIn("Built for Gemini", self.llms_txt)
        self.assertNotRegex(self.llms_txt, re.compile(r"\bgemini agent\b", re.IGNORECASE))
        self.assertNotRegex(self.llms_txt, re.compile(r"\bwatch-only\b", re.IGNORECASE))

    def test_wave5_no_stale_seven_label_references(self) -> None:
        stale_re = re.compile(
            r"\b(?:7|seven)\s+(?:action\s+tags|quick\s+action\s+tags|tier\s+a|purpose/action|urgency/action|utility\s+labels|tags|pills)\b",
            re.IGNORECASE,
        )
        targets = {
            "index.html": self.index_html,
            "demo/index.html": self.demo_html,
            "docs_ch1_to_5": self.docs_ch1_to_5,
            "docs_ch6": self.docs_ch6,
            "README.md": self.readme_text,
            "SECURITY.md": (REPO_ROOT / "SECURITY.md").read_text(encoding="utf-8"),
            "search-index.json": json.dumps(self.search_items),
            "llms.txt": self.llms_txt,
            "docs/WORKFLOWS.md": (REPO_ROOT / "docs/WORKFLOWS.md").read_text(encoding="utf-8"),
            "architecture/ARCHITECTURE.md": (REPO_ROOT / "architecture/ARCHITECTURE.md").read_text(encoding="utf-8"),
            "nexus-email-triage.md": (REPO_ROOT / "release/skills/nexus-email-triage.md").read_text(encoding="utf-8"),
            "nexus-inbox-hygiene.md": (REPO_ROOT / "release/skills/nexus-inbox-hygiene.md").read_text(encoding="utf-8"),
            "nexus-filter-compiler.md": (REPO_ROOT / "release/skills/nexus-filter-compiler.md").read_text(encoding="utf-8"),
            "nexus-weekly-report.md": (REPO_ROOT / "release/skills/nexus-weekly-report.md").read_text(encoding="utf-8"),
        }
        for label, text in targets.items():
            with self.subTest(surface=label):
                self.assertIsNone(stale_re.search(text), f"{label} still references 7 Tier A/action labels")

    def test_wave5_nine_label_taxonomy_and_hex_parity(self) -> None:
        for label, text in (
            ("index.html", self.index_html),
            ("docs_ch1_to_5", self.docs_ch1_to_5),
            ("README.md", self.readme_text),
            ("search-index.json", json.dumps(self.search_items)),
        ):
            with self.subTest(everyday_surface=label):
                self.assertIn("9 action tags", text.lower())
        self.assertIn("9 Tier A", self.docs_ch6)
        self.assertIn("Receipts", self.demo_html)
        self.assertIn("Statements", self.demo_html)

        triage = (REPO_ROOT / "release/skills/nexus-email-triage.md").read_text(encoding="utf-8")
        hygiene = (REPO_ROOT / "release/skills/nexus-inbox-hygiene.md").read_text(encoding="utf-8")
        compiler = (REPO_ROOT / "release/skills/nexus-filter-compiler.md").read_text(encoding="utf-8")
        report = (REPO_ROOT / "release/skills/nexus-weekly-report.md").read_text(encoding="utf-8")
        arch = (REPO_ROOT / "architecture/ARCHITECTURE.md").read_text(encoding="utf-8")
        security = (REPO_ROOT / "SECURITY.md").read_text(encoding="utf-8")

        tier_a_specs = (
            ("Security", "#822111", "#ffffff"),
            ("Action-Review", "#fb4c2f", "#ffffff"),
            ("Action-Reminder", "#ffad47", "#000000"),
            ("Action-Event", "#fad165", "#000000"),
            ("Orders", "#7a4706", "#ffffff"),
            ("Receipts", "#a46a21", "#ffffff"),
            ("Statements", "#434343", "#ffffff"),
            ("Digest", "#cccccc", "#000000"),
            ("Auto-Starred", "#e7e7e7", "#464646"),
        )
        for doc_name, doc_text in (
            ("nexus-email-triage.md", triage),
            ("nexus-weekly-report.md", report),
            ("ARCHITECTURE.md", arch),
        ):
            with self.subTest(doc=doc_name):
                self.assertIn("9 Tier A", doc_text if doc_name != "ARCHITECTURE.md" else arch.replace("Tier A — 9", "9 Tier A"))
                for label_name, bg_hex, fg_hex in tier_a_specs:
                    self.assertIn(label_name, doc_text)
                    self.assertIn(f"`{bg_hex}` / `{fg_hex}`", doc_text)
                self.assertIn("LABEL_HIDE", doc_text)

        for token in ("Paperless/Candidate", "document type", "ingestion trial flag", "statement"):
            self.assertIn(token, triage)

        for token in (
            "`Receipts`",
            "`Statements`",
            "`label:Orders`",
            "`label:Receipts`",
            "`label:Statements`",
            "Paperless/Candidate",
            "whether or not `Receipts` is already applied",
            "non-promo/auth/order/receipt/statement",
        ):
            self.assertIn(token, hygiene)
        self.assertIn("both `Orders` and `Receipts`", security)

        for token in (
            "`Orders`",
            "`Receipts`",
            "`Statements`",
            '"order confirmation"',
            '"order processing"',
            '"paid invoice"',
            '"monthly statement"',
            '"explanation of benefits"',
        ):
            self.assertIn(token, compiler)
        self.assertNotIn(" OR processing OR ", compiler)


if __name__ == "__main__":
    unittest.main()
