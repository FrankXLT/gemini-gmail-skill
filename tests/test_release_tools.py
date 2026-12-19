"""Unit tests for scripts/verify_manifest.py, scripts/pii_scan.py, and scripts/stage_pages.py."""

from __future__ import annotations

import contextlib
import hashlib
import io
import json
import os
import socket
import sys
import tempfile
import time
import unittest
import urllib.request
from pathlib import Path
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = REPO_ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import pii_scan  # noqa: E402
import stage_pages  # noqa: E402
import verify_manifest  # noqa: E402


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _write_file(base: Path, rel: str, content: bytes | str) -> str:
    target = base / rel
    target.parent.mkdir(parents=True, exist_ok=True)
    raw = content.encode("utf-8") if isinstance(content, str) else content
    target.write_bytes(raw)
    return _sha256(raw)


def _run_cli(fn, argv: list[str]) -> tuple[int, str, str]:
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = fn(argv)
    return code, out.getvalue(), err.getvalue()


def _fake_getaddrinfo(host: str, *_args: object, **_kwargs: object) -> list[tuple[object, ...]]:
    global_hosts = {"raw.githubusercontent.com", "cdn.githubusercontent.com", "example.com"}
    if host in global_hosts:
        return [(socket.AF_INET, socket.SOCK_STREAM, 6, "", ("93.184.216.34", 0))]
    if host == "non-global.example":
        return [(socket.AF_INET, socket.SOCK_STREAM, 6, "", ("127.0.0.1", 0))]
    raise socket.gaierror(f"unresolvable host: {host}")


class _FakeResponse:
    def __init__(self, body: bytes, content_length: str | None = None) -> None:
        self._stream = io.BytesIO(body)
        self.headers = {"Content-Length": content_length} if content_length is not None else {}

    def read(self, size: int = -1) -> bytes:
        return self._stream.read(size)

    def __enter__(self) -> _FakeResponse:
        return self

    def __exit__(self, *_: object) -> None:
        return None


class VerifyManifestTests(unittest.TestCase):
    def _make_base_repo(self, root: Path) -> tuple[str, str]:
        d1 = _write_file(root, "skills/a.md", "skill body\n")
        d2 = _write_file(root, "schemas/s.json", "{}\n")
        return d1, d2

    def test_all_three_manifest_layouts_pass(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            d1, d2 = self._make_base_repo(root)
            layouts = (
                [{"path": "skills/a.md", "sha256": d1.upper()}, {"path": "schemas/s.json", "sha256": d2}],
                {"skills/a.md": d1, "schemas/s.json": d2},
                {"skills/a.md": {"sha256": d1}, "schemas/s.json": {"sha256": d2}},
            )
            for idx, files_obj in enumerate(layouts):
                manifest_path = root / f"manifest_{idx}.json"
                manifest_path.write_text(json.dumps({"version": "1.0.0", "files": files_obj}), encoding="utf-8")
                code, out, _ = _run_cli(
                    verify_manifest.main, ["--root", str(root), "--manifest", str(manifest_path), "--json"]
                )
                self.assertEqual(code, 0)
                payload = json.loads(out)
                self.assertEqual(payload["status"], "pass")
                self.assertEqual(payload["verified"], 2)

    def test_missing_and_mismatched_files_return_exit_one(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            d1 = _write_file(root, "skills/a.md", "actual")
            manifest = {"files": {"skills/a.md": "0" * 64, "schemas/missing.json": d1}}
            (root / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
            code, out, _ = _run_cli(verify_manifest.main, ["--root", str(root), "--manifest", "manifest.json", "--json"])
            self.assertEqual(code, 1)
            payload = json.loads(out)
            self.assertEqual(payload["missing"], ["schemas/missing.json"])
            self.assertEqual([m["path"] for m in payload["mismatched"]], ["skills/a.md"])

    def test_strict_catches_unexpected_files_in_strict_dirs(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            d1 = _write_file(root, "skills/a.md", "ok")
            _write_file(root, "skills/extra.md", "extra")
            _write_file(root, "schemas/extra.json", "{}")
            _write_file(root, "examples/extra.txt", "extra")
            (root / "manifest.json").write_text(json.dumps({"files": {"skills/a.md": d1}}), encoding="utf-8")

            code_relaxed, _, _ = _run_cli(verify_manifest.main, ["--root", str(root), "--manifest", "manifest.json", "--json"])
            self.assertEqual(code_relaxed, 0)

            code_strict, out, _ = _run_cli(verify_manifest.main, ["--root", str(root), "--manifest", "manifest.json", "--strict", "--json"])
            self.assertEqual(code_strict, 1)
            self.assertEqual(json.loads(out)["unexpected"], ["examples/extra.txt", "schemas/extra.json", "skills/extra.md"])

    def test_manifest_syntax_duplicates_empty_and_sha_errors(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            d1 = _write_file(root, "skills/a.md", "ok")
            bad_manifests = [
                json.dumps({"files": {}}),
                json.dumps({"files": []}),
                json.dumps({"files": {"skills/a.md": "not-hex"}}),
                json.dumps({"files": {"../evil": "a" * 64}}),
                json.dumps({"files": {"/etc/passwd": "a" * 64}}),
                json.dumps({"files": {"sub\\evil": "a" * 64}}),
                json.dumps({"files": {"C:/foo": "a" * 64}}),
                json.dumps({"files": {"a\nb": "a" * 64}}),
                '{"files": {"skills/a.md": "' + d1 + '", "skills/a.md": "' + d1 + '"}}',
            ]
            for idx, raw_json in enumerate(bad_manifests):
                (root / "manifest.json").write_text(raw_json, encoding="utf-8")
                code, out, _ = _run_cli(verify_manifest.main, ["--root", str(root), "--manifest", "manifest.json", "--json"])
                self.assertEqual(code, 2, msg=f"case {idx}: {raw_json}")
                self.assertEqual(json.loads(out)["status"], "error")

    def test_symlink_escapes_and_strict_symlinks_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp, tempfile.TemporaryDirectory() as outside:
            outside_dir = Path(outside)
            outside_file = outside_dir / "secret.txt"
            outside_file.write_text("outside", encoding="utf-8")
            sha_out = _sha256(b"outside")

            # Direct, relative, and dangling symlinks as manifest targets.
            for idx, make_link in enumerate(
                (
                    lambda r: os.symlink(outside_file, r / "skills/link.txt"),
                    lambda r: os.symlink(os.path.relpath(outside_file, r / "skills"), r / "skills/link.txt"),
                    lambda r: os.symlink(outside_dir / "missing.txt", r / "skills/link.txt"),
                )
            ):
                root = Path(tmp) / f"case_{idx}"
                (root / "skills").mkdir(parents=True)
                make_link(root)
                (root / "manifest.json").write_text(json.dumps({"files": {"skills/link.txt": sha_out}}), encoding="utf-8")
                code, out, _ = _run_cli(verify_manifest.main, ["--root", str(root), "--manifest", "manifest.json", "--json"])
                self.assertEqual(code, 2, msg=f"symlink case {idx}")
                self.assertEqual(json.loads(out)["status"], "error")

            # Parent-dir symlink: skills -> outside_dir
            parent_root = Path(tmp) / "parent_link"
            parent_root.mkdir()
            (outside_dir / "a.md").write_text("outside", encoding="utf-8")
            os.symlink(outside_dir, parent_root / "skills")
            (parent_root / "manifest.json").write_text(json.dumps({"files": {"skills/a.md": sha_out}}), encoding="utf-8")
            code, _, _ = _run_cli(verify_manifest.main, ["--root", str(parent_root), "--manifest", "manifest.json", "--json"])
            self.assertEqual(code, 2)

            # Strict scan: examples -> outside_dir symlink.
            strict_root = Path(tmp) / "strict_examples"
            strict_root.mkdir()
            d1 = _write_file(strict_root, "skills/a.md", "ok")
            os.symlink(outside_dir, strict_root / "examples")
            (strict_root / "manifest.json").write_text(json.dumps({"files": {"skills/a.md": d1}}), encoding="utf-8")
            code, _, _ = _run_cli(verify_manifest.main, ["--root", str(strict_root), "--manifest", "manifest.json", "--strict", "--json"])
            self.assertEqual(code, 2)

            # Strict scan encountering a file symlink under skills.
            strict_file = Path(tmp) / "strict_file"
            strict_file.mkdir()
            d1 = _write_file(strict_file, "skills/a.md", "ok")
            os.symlink(outside_file, strict_file / "skills/extra_link.txt")
            (strict_file / "manifest.json").write_text(json.dumps({"files": {"skills/a.md": d1}}), encoding="utf-8")
            code, _, _ = _run_cli(verify_manifest.main, ["--root", str(strict_file), "--manifest", "manifest.json", "--strict", "--json"])
            self.assertEqual(code, 2)

    def test_resolve_manifest_arg_is_strictly_under_root(self) -> None:
        with tempfile.TemporaryDirectory() as root_tmp, tempfile.TemporaryDirectory() as cwd_tmp:
            root = Path(root_tmp).resolve()
            cwd = Path(cwd_tmp).resolve()
            (cwd / "only_cwd.json").write_text("{}", encoding="utf-8")
            sub_manifest = root / "sub/manifest.json"
            sub_manifest.parent.mkdir(parents=True)
            sub_manifest.write_text("{}", encoding="utf-8")
            with contextlib.chdir(cwd):
                self.assertEqual(verify_manifest._resolve_manifest_arg("sub/manifest.json", root), sub_manifest)
                with self.assertRaises(verify_manifest.ManifestError):
                    verify_manifest._resolve_manifest_arg("only_cwd.json", root)
                with self.assertRaises(verify_manifest.ManifestError):
                    verify_manifest._resolve_manifest_arg("../only_cwd.json", root)

    def test_compare_manifests_and_remote_fetch_guards(self) -> None:
        diff = verify_manifest.compare_manifests(
            {"version": "1.0.0", "schema_version": "1", "release_date": "2026-01-01"},
            {"a.txt": "1" * 64, "removed.txt": "2" * 64, "changed.txt": "3" * 64},
            {"version": "1.1.0", "schema_version": "1", "release_date": "2026-01-01"},
            {"a.txt": "1" * 64, "added.txt": "4" * 64, "changed.txt": "5" * 64},
        )
        self.assertEqual(diff["version_drift"], {"version": {"local": "1.0.0", "remote": "1.1.0"}})
        self.assertEqual(diff["added_remote"], ["added.txt"])
        self.assertEqual(diff["removed_remote"], ["removed.txt"])
        self.assertEqual(diff["changed_remote"], ["changed.txt"])

        raw_url = "https://raw.githubusercontent.com/org/repo/main/manifest.json"
        link_local = "169" + ".254.169.254"
        with mock.patch.object(verify_manifest.socket, "getaddrinfo", side_effect=_fake_getaddrinfo):
            for bad_url in (
                "http://raw.githubusercontent.com/manifest.json",
                "https://127.0.0.1/manifest.json",
                f"https://{link_local}/manifest.json",
                "https://non-global.example/manifest.json",
                "https://user:pass" + "@raw.githubusercontent.com/manifest.json",
            ):
                with self.assertRaises(verify_manifest.ManifestError, msg=bad_url):
                    verify_manifest.fetch_remote_manifest(bad_url)

            for resp in (
                _FakeResponse(b"{}", content_length=str(verify_manifest.MAX_REMOTE_BYTES + 1)),
                _FakeResponse(b"x" * (verify_manifest.MAX_REMOTE_BYTES + 5)),
                _FakeResponse(b"{}", content_length="\u00b2"),
            ):
                opener = mock.Mock()
                opener.open.return_value = resp
                with mock.patch.object(verify_manifest.urllib.request, "build_opener", return_value=opener):
                    with self.assertRaises(verify_manifest.ManifestError):
                        verify_manifest.fetch_remote_manifest(raw_url)

            remote_payload = json.dumps({"version": "2.0.0", "files": {"skills/a.md": "f" * 64}}).encode("utf-8")
            with tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                d1 = _write_file(root, "skills/a.md", "ok")
                (root / "manifest.json").write_text(json.dumps({"version": "1.0.0", "files": {"skills/a.md": d1}}), encoding="utf-8")
                opener = mock.Mock()
                opener.open.return_value = _FakeResponse(remote_payload)
                with mock.patch.object(verify_manifest.urllib.request, "build_opener", return_value=opener):
                    code, out, _ = _run_cli(
                        verify_manifest.main, ["--root", str(root), "--manifest", "manifest.json", "--remote-url", raw_url, "--json"]
                    )
                self.assertEqual(code, 1)
                remote = json.loads(out)["remote"]
                self.assertEqual(remote["changed_remote"], ["skills/a.md"])
                self.assertIn("version", remote["version_drift"])

    def test_https_only_redirect_handler(self) -> None:
        handler = verify_manifest._HttpsOnlyRedirectHandler()
        base_req = urllib.request.Request("https://raw.githubusercontent.com/manifest.json")
        fp = io.BytesIO(b"")
        with mock.patch.object(verify_manifest.socket, "getaddrinfo", side_effect=_fake_getaddrinfo):
            for bad_target in (
                "http://raw.githubusercontent.com/m.json",
                "file:///etc/passwd",
                "ftp://raw.githubusercontent.com/m.json",
                "//evil.example/m.json",
                "https://127.0.0.1/m.json",
                "https://user:pass" + "@example.com/m.json",
            ):
                with self.assertRaises(verify_manifest.ManifestError, msg=bad_target):
                    handler.redirect_request(base_req, fp, 302, "Found", {}, bad_target)

            accepted = handler.redirect_request(base_req, fp, 302, "Found", {}, "https://cdn.githubusercontent.com/v2/manifest.json")
            self.assertIsNotNone(accepted)
            self.assertEqual(accepted.full_url, "https://cdn.githubusercontent.com/v2/manifest.json")

    def test_strict_flags_unexpected_top_level_file_in_release_dir(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            rel_dir = Path(tmp) / "release"
            d1 = _write_file(rel_dir, "skills/a.md", "ok")
            _write_file(rel_dir, "stray.txt", "unexpected")
            (rel_dir / "manifest.json").write_text(json.dumps({"files": {"skills/a.md": d1}}), encoding="utf-8")
            code, out, _ = _run_cli(verify_manifest.main, ["--manifest", str(rel_dir / "manifest.json"), "--strict", "--json"])
            self.assertEqual(code, 1)
            self.assertEqual(json.loads(out)["unexpected"], ["stray.txt"])

    def test_live_release_manifest_passes_strict(self) -> None:
        with contextlib.chdir(REPO_ROOT):
            code, out, _ = _run_cli(verify_manifest.main, ["--strict", "--json"])
        self.assertEqual(code, 0)
        payload = json.loads(out)
        self.assertEqual((payload["status"], payload["verified"], payload["unexpected"]), ("pass", 7, []))


class PiiScanTests(unittest.TestCase):
    def test_clean_repo_and_mask_email_behavior(self) -> None:
        self.assertEqual(pii_scan.mask_email("a" + "@" + "b" + ".org"), "*@*.org")
        self.assertEqual(pii_scan.mask_email("a" + "@" + "b"), "*@*")
        self.assertEqual(pii_scan.mask_email("alice" + "@" + "sub.example-real" + ".org"), "a***@s***.e***.org")

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _write_file(root, "notes.txt", "Contact user@example.com or bot@alerts.example or dev@sub.example\n")
            code, out, _ = _run_cli(pii_scan.main, ["--root", str(root), "--json"])
            self.assertEqual(code, 0)
            self.assertEqual(json.loads(out)["finding_count"], 0)

    def test_real_email_exemptions_and_utf16_bom(self) -> None:
        real_email = "alice" + "@" + "example-real" + ".org"
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _write_file(root, "leak.txt", f"owner={real_email}\n")

            code, out, _ = _run_cli(pii_scan.main, ["--root", str(root), "--json"])
            self.assertEqual(code, 1)
            self.assertNotIn(real_email, out)
            payload = json.loads(out)
            self.assertEqual(payload["finding_count"], 1)
            self.assertEqual(payload["findings"][0]["category"], "email")

            code_dot, out_dot, _ = _run_cli(pii_scan.main, ["--root", str(root), "--allow-domain", ".", "--json"])
            self.assertEqual(code_dot, 1)
            self.assertEqual(json.loads(out_dot)["finding_count"], 1)

            code_email, _, _ = _run_cli(pii_scan.main, ["--root", str(root), "--allow-email", real_email, "--json"])
            self.assertEqual(code_email, 0)
            code_domain, _, _ = _run_cli(
                pii_scan.main, ["--root", str(root), "--allow-domain", "example-real" + ".org", "--json"]
            )
            self.assertEqual(code_domain, 0)

            (root / "leak.txt").unlink()
            _write_file(root, "utf16.txt", f"owner={real_email}\n".encode("utf-16"))
            u_code, u_out, _ = _run_cli(pii_scan.main, ["--root", str(root), "--json"])
            self.assertEqual(u_code, 1)
            u_payload = json.loads(u_out)
            self.assertEqual(u_payload["skipped_binary"], 0)
            self.assertEqual(u_payload["scanned_files"], 1)
            self.assertEqual(u_payload["finding_count"], 1)

    def test_drive_urls_and_allow_url_pattern_fullmatch(self) -> None:
        drive_variants = (
            "https://drive." + "google.com/drive/u/0/folders/" + "b" * 20,
            "HTTPS://DRIVE." + "GOOGLE.COM/file/d/" + "c" * 20,
            "https://drive." + "google.com/uc?export=download&id=" + "d" * 20,
            "https://drive.usercontent." + "google.com/download?id=" + "e" * 20,
            "https://docs." + "google.com/forms/d/" + "f" * 20,
            "https://script." + "google.com/d/" + "g" * 20,
        )
        lookalike = "https://drivex" + "google.com/file/d/" + "h" * 20
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _write_file(root, "urls.txt", "\n".join(drive_variants) + f"\n{lookalike}\n")
            code, out, _ = _run_cli(pii_scan.main, ["--root", str(root), "--json"])
            self.assertEqual(code, 1)
            payload = json.loads(out)
            self.assertEqual(payload["finding_count"], len(drive_variants))
            self.assertTrue(all(item["category"] == "drive_id" for item in payload["findings"]))

            target = drive_variants[1]
            (root / "urls.txt").write_text(f"{target}\n", encoding="utf-8")
            sub_code, sub_out, _ = _run_cli(
                pii_scan.main, ["--root", str(root), "--allow-url-pattern", "GOOGLE", "--json"]
            )
            self.assertEqual(sub_code, 1)
            self.assertEqual(json.loads(sub_out)["finding_count"], 1)

            full_pat = "HTTPS://DRIVE\\." + "GOOGLE\\.COM/file/d/" + "c" * 20
            ok_code, ok_out, _ = _run_cli(
                pii_scan.main, ["--root", str(root), "--allow-url-pattern", full_pat, "--json"]
            )
            self.assertEqual(ok_code, 0)
            self.assertEqual(json.loads(ok_out)["finding_count"], 0)

    def test_lan_hosts_percent_encoded_and_secrets(self) -> None:
        lan_hosts = ("NAS" + ".LAN", "mac" + ".local", "gw" + ".home.arpa", "api" + ".internal")
        pct_email = "alice" + "%40" + "example-real" + ".org"
        pct_drive = "https%3A%2F%2Fdrive." + "google.com%2Ffile%2Fd%2F" + "z" * 20
        secrets = (
            "1/" + "/0" + "a" * 42,
            "AK" + "IA" + "IOSFODNN7EXAMPLE",
            "xox" + "b-1234567890-abcdef",
            "gh" + "o_" + "A" * 36,
            "-----" + "BEG" + "IN RSA " + "PRIV" + "ATE KEY-----",
        )
        t0 = time.monotonic()
        self.assertIsNone(pii_scan.LAN_HOST_RE.search("a." * 5000 + "x"))
        self.assertLess(time.monotonic() - t0, 0.5)

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            lines = [*lan_hosts, "docs" + ".lang", pct_email, pct_drive, *secrets, "BEGIN PRIVATE KEY without dashes"]
            _write_file(root, "mixed.txt", "\n".join(lines) + "\n")
            code, out, _ = _run_cli(pii_scan.main, ["--root", str(root), "--json"])
            self.assertEqual(code, 1)
            payload = json.loads(out)
            self.assertEqual(payload["finding_count"], len(lan_hosts) + 2 + len(secrets))
            for raw in (*lan_hosts, *secrets):
                self.assertNotIn(raw, out)
            cats = [item["category"] for item in payload["findings"]]
            self.assertEqual(cats.count("lan_host"), len(lan_hosts))
            self.assertEqual(cats.count("email"), 1)
            self.assertEqual(cats.count("drive_id"), 1)
            self.assertEqual(cats.count("secret"), len(secrets))

    def test_denylist_outside_and_inside_root_and_cli_errors(self) -> None:
        drive_url = "https://drive." + "google.com/file/d/" + "a" * 25
        lan_ip = "192" + "." + "168" + ".1.10"
        lan_host = "printer" + ".lan"
        secret_tok = "AI" + "za" + "X" * 35
        deny_term = "Project" + "Codename" + "42"

        with tempfile.TemporaryDirectory() as tmp, tempfile.TemporaryDirectory() as deny_tmp:
            root = Path(tmp)
            deny_file = Path(deny_tmp) / "deny.txt"
            deny_file.write_text(f"# comment\n{deny_term}\n", encoding="utf-8")
            _write_file(root, "mixed.txt", f"d={drive_url}\nip={lan_ip}\nh={lan_host}\ns={secret_tok}\nt={deny_term}\n")
            code, out, _ = _run_cli(pii_scan.main, ["--root", str(root), "--deny-file", str(deny_file), "--json"])
            self.assertEqual(code, 1)
            payload = json.loads(out)
            self.assertEqual(payload["finding_count"], 5)
            self.assertEqual({i["category"] for i in payload["findings"]}, {"drive_id", "lan_ip", "lan_host", "secret", "denylist"})

            (root / "mixed.txt").write_text(f"only={deny_term}\n", encoding="utf-8")
            with mock.patch.dict(os.environ, {"PII_SCAN_DENY_FILE": str(deny_file)}):
                env_code, env_out, _ = _run_cli(pii_scan.main, ["--root", str(root), "--json"])
            self.assertEqual(env_code, 1)
            env_payload = json.loads(env_out)
            self.assertEqual(env_payload["finding_count"], 1)
            self.assertEqual(env_payload["findings"][0]["category"], "denylist")

            inner_deny = root / "deny.txt"
            inner_deny.write_text(f"{deny_term}\n", encoding="utf-8")
            in_code, in_out, _ = _run_cli(pii_scan.main, ["--root", str(root), "--deny-file", str(inner_deny), "--json"])
            self.assertEqual(in_code, 1)
            in_payload = json.loads(in_out)
            self.assertEqual(in_payload["finding_count"], 2)
            self.assertTrue(any("is inside root" in note for note in in_payload["notes"]))

            (root / "mixed.txt").unlink()
            inner_deny.unlink()
            _write_file(root, "blob.bin", b"BIN\x00" + secret_tok.encode("ascii"))
            bin_code, bin_out, _ = _run_cli(pii_scan.main, ["--root", str(root), "--json"])
            self.assertEqual(bin_code, 0)
            self.assertEqual(json.loads(bin_out)["skipped_binary"], 1)
            self.assertEqual(json.loads(bin_out)["finding_count"], 0)

            bad_re_code, _, bad_re_err = _run_cli(pii_scan.main, ["--root", str(root), "--allow-url-pattern", "[unclosed"])
            self.assertEqual(bad_re_code, 2)
            self.assertIn("Invalid --allow-url-pattern", bad_re_err)

            err_code, _, err = _run_cli(pii_scan.main, ["--root", str(root / "does-not-exist")])
            self.assertEqual(err_code, 2)
            self.assertIn("Root path does not exist", err)


class StagePagesTests(unittest.TestCase):
    def test_rejects_unsafe_out_stages_repo_and_checks_links(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "repo"
            (repo / ".git").mkdir(parents=True)
            (repo / "scripts").mkdir(parents=True)
            _write_file(repo, "docs/index.html", '<a href="release/m.json">m</a><img src="architecture/d.svg">')
            _write_file(repo, "release/m.json", "{}")
            _write_file(repo, "architecture/d.svg", "<svg/>")
            for bad_out in (".", "..", "docs", ".git", ".github", "scripts", "tests", "scripts/sub"):
                code, _, err = _run_cli(stage_pages.main, ["--root", str(repo), "--out", bad_out])
                self.assertEqual(code, 2, msg=bad_out)
                self.assertIn("ERROR:", err)

            out_dir = repo / "_site"
            ok_code, _, _ = _run_cli(stage_pages.main, ["--root", str(repo), "--out", "_site", "--check"])
            self.assertEqual(ok_code, 0)
            for rel in (".nojekyll", "index.html", "release/m.json", "architecture/d.svg"):
                self.assertTrue((out_dir / rel).is_file(), msg=rel)
            self.assertEqual(stage_pages.check_staged_site(out_dir, repo / "docs"), [])

            _write_file(repo, "docs/index.html", '<a href="missing.html">broken</a>')
            bad_code, _, bad_err = _run_cli(stage_pages.main, ["--root", str(repo), "--out", "_site", "--check"])
            self.assertEqual(bad_code, 1)
            self.assertIn("broken", bad_err)
            self.assertTrue(any("broken" in e for e in stage_pages.check_staged_site(out_dir, repo / "docs")))

    def test_rejects_source_symlinks_out_symlinks_and_malformed_urls(self) -> None:
        with tempfile.TemporaryDirectory() as tmp, tempfile.TemporaryDirectory() as outside:
            repo = Path(tmp) / "repo"
            _write_file(repo, "docs/index.html", "<a href=\"release/m.json\">ok</a>")
            _write_file(repo, "release/m.json", "{}")
            _write_file(repo, "architecture/d.svg", "<svg/>")
            secret = Path(outside) / "secret.txt"
            secret.write_text("secret", encoding="utf-8")

            # Symlink inside docs/ must be rejected before copying
            os.symlink(secret, repo / "docs/leak.txt")
            code, _, err = _run_cli(stage_pages.main, ["--root", str(repo), "--out", "_site"])
            self.assertEqual(code, 2)
            self.assertIn("Symlink rejected", err)
            (repo / "docs/leak.txt").unlink()

            # Intermediate symlink parent in --out must be rejected
            (repo / "linked_parent").mkdir()
            os.symlink(outside, repo / "linked_parent/inner")
            p_code, _, p_err = _run_cli(stage_pages.main, ["--root", str(repo), "--out", "linked_parent/inner/sub"])
            self.assertEqual(p_code, 2)
            self.assertIn("symlink", p_err.lower())

            # Malformed IPv6 URL triggers ValueError inside urlsplit -> reported cleanly
            _write_file(repo, "docs/index.html", '<a href="http://[invalid">bad</a>')
            m_code, _, m_err = _run_cli(stage_pages.main, ["--root", str(repo), "--out", "_site", "--check"])
            self.assertEqual(m_code, 1)
            self.assertIn("malformed", m_err)

    def test_live_repo_stages_oaw_routes_and_search_index(self) -> None:
        import re

        with tempfile.TemporaryDirectory() as tmp:
            tmp_site = Path(tmp) / "tmp_site"
            code, _, err = _run_cli(stage_pages.main, ["--root", str(REPO_ROOT), "--out", str(tmp_site), "--check"])
            self.assertEqual(code, 0, msg=err)
            required = (
                ".nojekyll", "index.html", "demo/index.html", "docs/index.html",
                "how-it-works.html", "report-preview.html", "search-index.json",
                "assets/oaw_tokens.css", "assets/oaw_topbar.css",
                "assets/oaw_search.css", "assets/oaw_search.js",
                "assets/site.css", "assets/site.js", "assets/docs.css", "assets/docs.js",
            )
            for rel in required:
                self.assertTrue((tmp_site / rel).is_file(), msg=rel)
            tokens_css = (REPO_ROOT / "docs/assets/oaw_tokens.css").read_text(encoding="utf-8")
            site_css = (REPO_ROOT / "docs/assets/site.css").read_text(encoding="utf-8")
            self.assertIn("font-size: 16px", tokens_css)
            for css_text in (tokens_css, site_css):
                self.assertNotIn("clamp(16px, calc(12.4px + 0.25vw), 22px)", css_text)
                self.assertNotRegex(css_text, r"font-size:\s*clamp\([^)]*22px")
            page_html = {
                p: (tmp_site / p).read_text(encoding="utf-8")
                for p in ("index.html", "demo/index.html", "docs/index.html")
            }
            for page, html in page_html.items():
                for needle in ("btnContextSwitcher", "oaw_search.css", "oaw_search.js", "https://oaworkbench.org/"):
                    self.assertIn(needle, html, msg=f"{page}: {needle}")
                self.assertNotIn("www.oaworkbench.org", html, msg=page)
                self.assertNotIn("<hr", html.lower(), msg=page)
                self.assertRegex(
                    html,
                    r'(?s)<button[^>]*\bid=["\']btnContextSwitcher["\'][^>]*>(?:(?!</button>).)*?<svg\b',
                    msg=page,
                )
            docs_html = page_html["docs/index.html"]
            docs_css = (REPO_ROOT / "docs/assets/docs.css").read_text(encoding="utf-8")
            docs_js = (REPO_ROOT / "docs/assets/docs.js").read_text(encoding="utf-8")
            self.assertIn("docs.css", docs_html)
            self.assertIn("docs.js", docs_html)
            for asset_name, asset_text in (("docs.css", docs_css), ("docs.js", docs_js)):
                self.assertNotIn("scroll-target-group", asset_text, msg=asset_name)
                self.assertNotIn(":target-current", asset_text, msg=asset_name)
            self.assertIn("everyday definitions glossary.", page_html["index.html"])
            for cid in (
                "gemini-setup-guide", "schedules-observing", "lifecycle", "observing-mode",
                "hygiene-trials", "decisions", "glossary", "reference-index",
            ):
                self.assertIn(f'id="{cid}"', docs_html, msg=cid)
            index_data = json.loads((tmp_site / "search-index.json").read_text(encoding="utf-8"))
            self.assertEqual(index_data["project"], "gemini-gmail-skill")
            self.assertTrue(index_data["items"])
            self.assertIn("Key Files & Release Bundle", {item["title"] for item in index_data["items"]})
            route_map = {"./": "index.html", "./docs/": "docs/index.html", "./demo/": "demo/index.html"}
            for item in index_data["items"]:
                for key in ("title", "path", "url", "summary"):
                    self.assertIn(key, item)
                self.assertFalse(item["path"].startswith("/"), msg=item["path"])
                if "#" in item["path"]:
                    base, frag = item["path"].split("#", 1)
                    if base in route_map:
                        self.assertIn(f'id="{frag}"', page_html[route_map[base]], msg=item["path"])
            self.assertIn("./docs/", (tmp_site / "how-it-works.html").read_text(encoding="utf-8"))
            self.assertIn("./demo/", (tmp_site / "report-preview.html").read_text(encoding="utf-8"))


class VerifyManifestHardeningTests(unittest.TestCase):
    def test_bytes_mismatch_intra_symlink_release_subdir_and_proxy_bypass(self) -> None:
        import http.client

        with tempfile.TemporaryDirectory() as tmp:
            rel_dir = Path(tmp) / "release"
            d1 = _write_file(rel_dir, "skills/a.md", "abc")
            (rel_dir / "manifest.json").write_text(
                json.dumps({"files": [{"path": "skills/a.md", "sha256": d1, "bytes": 99}]}), encoding="utf-8"
            )
            code, out, _ = _run_cli(verify_manifest.main, ["--manifest", str(rel_dir / "manifest.json"), "--json"])
            self.assertEqual(code, 1)
            payload = json.loads(out)
            self.assertEqual(payload["mismatched"][0]["expected_bytes"], "99")
            self.assertEqual(payload["mismatched"][0]["actual_bytes"], "3")

            # Unexpected subdirectory directly under release/
            (rel_dir / "extra_dir").mkdir()
            (rel_dir / "manifest.json").write_text(
                json.dumps({"files": [{"path": "skills/a.md", "sha256": d1, "bytes": 3}]}), encoding="utf-8"
            )
            s_code, s_out, _ = _run_cli(
                verify_manifest.main, ["--manifest", str(rel_dir / "manifest.json"), "--strict", "--json"]
            )
            self.assertEqual(s_code, 1)
            self.assertEqual(json.loads(s_out)["unexpected"], ["extra_dir"])

            # Intra-repo parent symlink must be rejected
            _write_file(rel_dir, "skills/real/sub.md", "ok")
            os.symlink(rel_dir / "skills/real", rel_dir / "skills/alias")
            with self.assertRaises(verify_manifest.ManifestError):
                verify_manifest.resolve_safe_path("skills/alias/sub.md", rel_dir.resolve())

        # Remote fetch disables env proxies and wraps HTTPException
        opener = mock.Mock()
        opener.open.side_effect = http.client.HTTPException("bad gateway")
        with mock.patch.object(verify_manifest.socket, "getaddrinfo", side_effect=_fake_getaddrinfo):
            with mock.patch.object(verify_manifest.urllib.request, "build_opener", return_value=opener) as bo_mock:
                with self.assertRaises(verify_manifest.ManifestError):
                    verify_manifest.fetch_remote_manifest("https://raw.githubusercontent.com/org/repo/main/manifest.json")
                self.assertTrue(any(isinstance(a, urllib.request.ProxyHandler) for a in bo_mock.call_args.args))


if __name__ == "__main__":
    unittest.main()
