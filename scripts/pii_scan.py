#!/usr/bin/env python3
"""Scan repository text files for accidental PII, Drive IDs, LAN addresses, and secrets.

Note: bare Drive/Sheet IDs outside URLs require ``--deny-file`` for detection.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import urllib.parse
from collections.abc import Sequence
from dataclasses import asdict, dataclass
from pathlib import Path

DEFAULT_EXCLUDE_DIRS: frozenset[str] = frozenset(
    {".git", "__pycache__", ".pytest_cache", ".ruff_cache", ".venv", "node_modules"}
)
DEFAULT_ALLOWED_DOMAINS: frozenset[str] = frozenset(
    {"example", "example.com", "example.org", "example.net", "localhost"}
)
BINARY_CHECK_BYTES = 8192
MAX_FILE_BYTES = 10 * 1024 * 1024
MAX_DENY_FILE_BYTES = 1 * 1024 * 1024
LINE_SPLIT_RE = re.compile(r"\r\n|\n|\r")

_OCTET = r"(?:25[0-5]|2[0-4]\d|1\d\d|[1-9]?\d)"
EMAIL_RE = re.compile(
    r"(?<![A-Za-z0-9._%+-])"
    r"([A-Za-z0-9._%+-]+@(?:[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}|example|localhost))"
    r"(?![A-Za-z0-9-])"
)
DRIVE_URL_RE = re.compile(
    r"(?:https?://)?(?:"
    r"drive\.google\.com/(?:a/[^/\s]+/)?(?:u/\d+/)?"
    r"(?:file/d/|drive/(?:u/\d+/)?folders/|drive/shared-drives/|open\?(?:[^\s\"'<>#]*&)?id=|uc\?(?:[^\s\"'<>#]*&)?id=)|"
    r"drive\.usercontent\.google\.com/download\?(?:[^\s\"'<>#]*&)?id=|"
    r"docs\.google\.com/(?:a/[^/\s]+/)?(?:u/\d+/)?(?:document|spreadsheets|presentation|forms|drawings)/d/|"
    r"script\.google\.com/(?:a/[^/\s]+/)?(?:u/\d+/)?d/"
    r")[A-Za-z0-9_-]{15,}[^\s\"'`<>)\]]*",
    re.IGNORECASE,
)
LAN_IP_RE = re.compile(
    r"(?:(?<![A-Za-z0-9_.])"
    rf"(?:192\.168\.{_OCTET}\.{_OCTET}|10\.{_OCTET}\.{_OCTET}\.{_OCTET}"
    rf"|172\.(?:1[6-9]|2\d|3[01])\.{_OCTET}\.{_OCTET}|169\.254\.{_OCTET}\.{_OCTET}"
    rf"|100\.(?:6[4-9]|[7-9]\d|1[01]\d|12[0-7])\.{_OCTET}\.{_OCTET})(?!(?:\.\d|[A-Za-z0-9_]))"
    r"|\b(?:fe80|fc[0-9a-f]{2}|fd[0-9a-f]{2}):[0-9a-f:]{2,}\b)",
    re.IGNORECASE,
)
LAN_HOST_RE = re.compile(
    r"(?<![A-Za-z0-9_.-])(?:[A-Za-z0-9-]+\.)+(?:lan|local|home\.arpa|internal)(?![A-Za-z0-9_-]|\.[A-Za-z])",
    re.IGNORECASE,
)
SECRET_PATTERNS: tuple[re.Pattern[str], ...] = (
    re.compile(r"(?<![A-Za-z0-9_-])" + "AI" + "za" + r"[0-9A-Za-z_-]{35,}(?![A-Za-z0-9_-])"),
    re.compile(r"(?<![A-Za-z0-9_-])" + "ya" + "29" + r"\.[0-9A-Za-z._-]{12,}"),
    re.compile(r"(?<![A-Za-z0-9_-])" + "1//" + r"0[0-9A-Za-z_-]{40,}(?![A-Za-z0-9_-])"),
    re.compile(r"(?<![A-Za-z0-9_-])" + "GOC" + "SPX-" + r"[A-Za-z0-9_-]{12,}(?![A-Za-z0-9_-])"),
    re.compile(r"(?<![A-Za-z0-9_-])" + "gh" + "p_" + r"[A-Za-z0-9]{16,}(?![A-Za-z0-9_])"),
    re.compile(r"(?<![A-Za-z0-9_-])" + "gh" + r"[ousr]_[0-9A-Za-z]{36}(?![A-Za-z0-9_])"),
    re.compile(r"(?<![A-Za-z0-9_-])" + "github_" + "pat_" + r"[A-Za-z0-9_]{16,}(?![A-Za-z0-9_])"),
    re.compile(r"(?<![A-Za-z0-9_-])" + "(?:AK" + "IA|AS" + "IA)" + r"[0-9A-Z]{16}(?![A-Za-z0-9_-])"),
    re.compile(r"(?<![A-Za-z0-9_-])" + "xox" + r"[baprs]-[0-9A-Za-z-]{10,}(?![A-Za-z0-9_-])"),
    re.compile(r"(?<![A-Za-z0-9_-])" + "s" + "k-" + r"[A-Za-z0-9_-]{20,}(?![A-Za-z0-9_-])"),
    re.compile(r"-----" + "BEG" + "IN [A-Z0-9 ]*" + "PRIV" + "ATE KEY-----"),
)


class ScanConfigError(ValueError):
    """Raised when scanner configuration, paths, or regexes are invalid."""


@dataclass(frozen=True)
class Finding:
    """Represents a single masked scan match."""

    path: str
    line: int
    column: int
    category: str
    preview: str

    def to_dict(self) -> dict[str, object]:
        return asdict(self)


@dataclass(frozen=True)
class ScanResult:
    """Aggregated result from scanning a repository."""

    root: str
    scanned_files: int
    skipped_binary: int
    findings: tuple[Finding, ...]
    notes: tuple[str, ...]

    def to_dict(self) -> dict[str, object]:
        return {
            "root": self.root,
            "scanned_files": self.scanned_files,
            "skipped_binary": self.skipped_binary,
            "finding_count": len(self.findings),
            "findings": [item.to_dict() for item in self.findings],
            "notes": list(self.notes),
        }


def _mask_label(part: str) -> str:
    return "*" if len(part) <= 1 else f"{part[0]}***"


def mask_email(email: str) -> str:
    """Mask an email address while preserving only multi-char first letters and TLD."""
    local, _, domain = email.partition("@")
    masked_local = _mask_label(local)
    if "." not in domain:
        return f"{masked_local}@{_mask_label(domain)}"
    labels = domain.split(".")
    masked_labels = [_mask_label(lbl) for lbl in labels[:-1]] + [labels[-1]]
    return f"{masked_local}@{'.'.join(masked_labels)}"


def mask_token(value: str) -> str:
    """Mask a non-email sensitive match without echoing raw characters."""
    return f"[REDACTED:{len(value)}chars]"


def _is_email_allowed(email: str, allow_emails: frozenset[str], allow_domains: frozenset[str]) -> bool:
    lowered = email.lower()
    if lowered in allow_emails:
        return True
    domain = lowered.rsplit("@", 1)[1]
    if domain in DEFAULT_ALLOWED_DOMAINS or domain.endswith(".example"):
        return True
    return any(domain == allowed or domain.endswith(f".{allowed}") for allowed in allow_domains)


def load_deny_terms(deny_file: str | Path) -> tuple[str, ...]:
    """Load literal case-insensitive deny terms from a UTF-8 file."""
    path = Path(deny_file)
    if not path.is_file():
        raise ScanConfigError(f"Deny file not found: {deny_file}")
    try:
        with path.open("rb") as handle:
            if os.fstat(handle.fileno()).st_size > MAX_DENY_FILE_BYTES:
                raise ScanConfigError(f"Deny file exceeds {MAX_DENY_FILE_BYTES} bytes: {deny_file}")
            data = handle.read(MAX_DENY_FILE_BYTES + 1)
        if len(data) > MAX_DENY_FILE_BYTES:
            raise ScanConfigError(f"Deny file exceeds {MAX_DENY_FILE_BYTES} bytes: {deny_file}")
        raw = data.decode("utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        raise ScanConfigError(f"Cannot read UTF-8 deny file {deny_file}: {exc}") from exc
    terms = [c for line in LINE_SPLIT_RE.split(raw) if (c := line.strip()) and not c.startswith("#")]
    return tuple(dict.fromkeys(terms))


def _compile_deny_pattern(terms: Sequence[str]) -> re.Pattern[str] | None:
    cleaned = [term for term in terms if term]
    if not cleaned:
        return None
    ordered = sorted(set(cleaned), key=len, reverse=True)
    return re.compile("|".join(re.escape(term) for term in ordered), re.IGNORECASE)


def _compile_url_patterns(patterns: Sequence[str]) -> tuple[re.Pattern[str], ...]:
    compiled: list[re.Pattern[str]] = []
    for raw_pattern in patterns:
        try:
            compiled.append(re.compile(raw_pattern))
        except re.error as exc:
            raise ScanConfigError(f"Invalid --allow-url-pattern regex {raw_pattern!r}: {exc}") from exc
    return tuple(compiled)


def _read_text_file(path: Path) -> tuple[str | None, str | None]:
    """Return (decoded_text, status); status is 'binary', 'oversized', encoding if lossy, or None."""
    with path.open("rb") as handle:
        if os.fstat(handle.fileno()).st_size > MAX_FILE_BYTES:
            return None, "oversized"
        head = handle.read(min(BINARY_CHECK_BYTES, MAX_FILE_BYTES + 1))
        if head.startswith((b"\xff\xfe\x00\x00", b"\x00\x00\xfe\xff")):
            encoding = "utf-32"
        elif head.startswith((b"\xff\xfe", b"\xfe\xff")):
            encoding = "utf-16"
        elif b"\x00" in head:
            return None, "binary"
        else:
            encoding = "utf-8"
        rest = handle.read(MAX_FILE_BYTES + 1 - len(head))
        if len(head) + len(rest) > MAX_FILE_BYTES:
            return None, "oversized"
        raw = head + rest
    try:
        return raw.decode(encoding), None
    except UnicodeDecodeError:
        return raw.decode(encoding, errors="replace"), encoding.upper()


def _iter_target_files(root_path: Path, excluded_dirs: frozenset[str], notes: list[str]) -> list[tuple[Path, str]]:
    if root_path.is_file():
        return [(root_path, root_path.name)]
    targets: list[tuple[Path, str]] = []
    skipped_symlinks = 0

    def _on_walk_error(exc: OSError) -> None:
        target = Path(exc.filename) if exc.filename else root_path
        try:
            rel = target.relative_to(root_path).as_posix() or "."
        except ValueError:
            rel = str(target)
        notes.append(f"Skipped unreadable directory {rel}: {exc}")

    for dirpath, dirnames, filenames in os.walk(root_path, topdown=True, followlinks=False, onerror=_on_walk_error):
        current_dir = Path(dirpath)
        kept_dirs: list[str] = []
        for dirname in sorted(d for d in dirnames if d not in excluded_dirs):
            if (current_dir / dirname).is_symlink():
                skipped_symlinks += 1
            else:
                kept_dirs.append(dirname)
        dirnames[:] = kept_dirs
        for filename in sorted(filenames):
            candidate = current_dir / filename
            if candidate.is_symlink():
                skipped_symlinks += 1
            elif candidate.is_file():
                targets.append((candidate, candidate.relative_to(root_path).as_posix()))
    if skipped_symlinks:
        notes.append(f"Skipped {skipped_symlinks} symlink(s) under root.")
    return targets


def _scan_email_and_drive(
    rel_path: str,
    line_num: int,
    text: str,
    allow_emails: frozenset[str],
    allow_domains: frozenset[str],
    allow_url_patterns: tuple[re.Pattern[str], ...],
) -> list[Finding]:
    findings: list[Finding] = []
    for match in EMAIL_RE.finditer(text):
        email = match.group(1)
        if not _is_email_allowed(email, allow_emails, allow_domains):
            findings.append(Finding(rel_path, line_num, match.start(1) + 1, "email", mask_email(email)))
    for match in DRIVE_URL_RE.finditer(text):
        url = match.group(0).rstrip(".,;:")
        if not any(pat.fullmatch(url) for pat in allow_url_patterns):
            findings.append(Finding(rel_path, line_num, match.start() + 1, "drive_id", mask_token(url)))
    return findings


def _scan_line(
    rel_path: str,
    line_num: int,
    line: str,
    allow_emails: frozenset[str],
    allow_domains: frozenset[str],
    allow_url_patterns: tuple[re.Pattern[str], ...],
    deny_pattern: re.Pattern[str] | None,
) -> list[Finding]:
    findings = _scan_email_and_drive(rel_path, line_num, line, allow_emails, allow_domains, allow_url_patterns)
    lowered = line.lower()
    if "%40" in lowered or "%2f" in lowered:
        decoded = urllib.parse.unquote(line)
        if decoded != line:
            seen = {(f.category, f.line, f.preview) for f in findings}
            for item in _scan_email_and_drive(rel_path, line_num, decoded, allow_emails, allow_domains, allow_url_patterns):
                if (key := (item.category, item.line, item.preview)) not in seen:
                    seen.add(key)
                    findings.append(item)
    for category, pattern in (("lan_ip", LAN_IP_RE), ("lan_host", LAN_HOST_RE)):
        for match in pattern.finditer(line):
            findings.append(Finding(rel_path, line_num, match.start() + 1, category, mask_token(match.group(0))))
    for pattern in SECRET_PATTERNS:
        for match in pattern.finditer(line):
            findings.append(Finding(rel_path, line_num, match.start() + 1, "secret", mask_token(match.group(0))))
    if deny_pattern is not None:
        for match in deny_pattern.finditer(line):
            findings.append(Finding(rel_path, line_num, match.start() + 1, "denylist", mask_token(match.group(0))))
    return findings


def scan_repository(
    root: str | Path = ".",
    deny_terms: Sequence[str] = (),
    deny_file: str | Path | None = None,
    allow_emails: Sequence[str] = (),
    allow_domains: Sequence[str] = (),
    allow_url_patterns: Sequence[str] = (),
    exclude_dirs: Sequence[str] = (),
) -> ScanResult:
    """Scan files under root and return a ScanResult with masked findings."""
    root_path = Path(root)
    if not root_path.exists():
        raise ScanConfigError(f"Root path does not exist: {root}")
    combined_terms = list(deny_terms)
    notes: list[str] = []
    if deny_file is not None:
        combined_terms.extend(load_deny_terms(deny_file))
        try:
            rel_deny = Path(deny_file).resolve().relative_to(root_path.resolve())
            notes.append(f"Deny file ({rel_deny.as_posix() or '.'}) is inside root; scanning may flag its own entries.")
        except ValueError:
            pass

    deny_pattern = _compile_deny_pattern(combined_terms)
    compiled_url_allows = _compile_url_patterns(allow_url_patterns)
    norm_emails = frozenset(e.strip().lower() for e in allow_emails if e.strip())
    norm_domains = frozenset(cleaned for d in allow_domains if (cleaned := d.strip().lower().lstrip(".")))
    excluded = DEFAULT_EXCLUDE_DIRS | frozenset(exclude_dirs)

    findings: list[Finding] = []
    scanned_files = skipped_binary = 0
    for file_path, rel_path in _iter_target_files(root_path, excluded, notes):
        try:
            text, status = _read_text_file(file_path)
        except OSError as exc:
            notes.append(f"Skipped unreadable file {rel_path}: {exc}")
            continue
        if status == "binary":
            skipped_binary += 1
            continue
        if status == "oversized" or text is None:
            notes.append(f"Skipped oversized file {rel_path} (exceeds {MAX_FILE_BYTES} bytes)")
            continue
        scanned_files += 1
        if status is not None:
            notes.append(f"Replaced invalid {status} bytes in {rel_path}")
        for line_num, line in enumerate(LINE_SPLIT_RE.split(text), start=1):
            findings.extend(_scan_line(rel_path, line_num, line, norm_emails, norm_domains, compiled_url_allows, deny_pattern))

    return ScanResult(str(root), scanned_files, skipped_binary, tuple(findings), tuple(notes))


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Scan repository text files for PII, LAN hosts, and secrets.")
    parser.add_argument("--root", default=".", help="Root directory or file to scan (default: .)")
    parser.add_argument("--deny-file", default=None, help="Optional UTF-8 denylist file (fallback: PII_SCAN_DENY_FILE)")
    parser.add_argument("--allow-email", action="append", default=[], help="Allowed email address (repeatable)")
    parser.add_argument("--allow-domain", action="append", default=[], help="Allowed domain or parent domain (repeatable)")
    parser.add_argument("--allow-url-pattern", action="append", default=[], help="Regex for approved URLs (repeatable)")
    parser.add_argument("--exclude-dir", action="append", default=[], help="Extra directory name to exclude (repeatable)")
    parser.add_argument("--json", action="store_true", dest="json_output", help="Emit compact JSON summary")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """CLI entrypoint; returns 0 if clean, 1 if findings detected, 2 on error."""
    args = _build_parser().parse_args(list(argv) if argv is not None else None)
    deny_file = args.deny_file or os.environ.get("PII_SCAN_DENY_FILE") or None
    try:
        result = scan_repository(
            root=args.root,
            deny_file=deny_file,
            allow_emails=args.allow_email,
            allow_domains=args.allow_domain,
            allow_url_patterns=args.allow_url_pattern,
            exclude_dirs=args.exclude_dir,
        )
    except ScanConfigError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    if args.json_output:
        print(json.dumps(result.to_dict(), separators=(",", ":")))
    else:
        if result.findings:
            for item in result.findings:
                print(f"{item.path}:{item.line}:{item.column}: [{item.category}] {item.preview}")
            suffix = f" ({result.skipped_binary} binary skipped)" if result.skipped_binary else ""
            print(f"Found {len(result.findings)} issue(s) across {result.scanned_files} file(s){suffix}.")
        else:
            print(f"Clean: 0 findings across {result.scanned_files} file(s) ({result.skipped_binary} binary skipped).")
        for note in result.notes:
            print(f"note: {note}")
    return 1 if result.findings else 0


if __name__ == "__main__":
    raise SystemExit(main())
