#!/usr/bin/env python3
"""Stage static files into _site/ for GitHub Pages and verify local links."""

from __future__ import annotations

import argparse
import os
import shutil
import sys
import urllib.parse
from html.parser import HTMLParser
from pathlib import Path

SOURCE_DIRS = ("docs", "release", "architecture")
PROTECTED_DIRS = (".git", ".github", "scripts", "tests", *SOURCE_DIRS)


class StageError(Exception):
    """Raised on unsafe staging paths, missing sources, or broken staged links."""


class _LinkExtractor(HTMLParser):
    """Collect href and src attribute values from HTML start tags."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.links: list[tuple[str, str]] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        for attr, value in attrs:
            if attr in ("href", "src") and value is not None:
                self.links.append((attr, value))


def _resolve_safe_out(out_arg: str, root_resolved: Path) -> Path:
    """Resolve --out and reject unsafe targets such as '.', '..', '.git', or source dirs."""
    if not out_arg or not out_arg.strip():
        raise StageError("--out must be a non-empty path.")
    raw = Path(out_arg)
    if ".." in raw.parts:
        raise StageError(f"Unsafe --out path containing '..': {out_arg!r}")
    candidate = raw if raw.is_absolute() else root_resolved / raw
    if not raw.is_absolute():
        curr = root_resolved
        for part in raw.parts:
            curr = curr / part
            if curr.is_symlink():
                raise StageError(f"Refusing symlink component in --out target: {out_arg!r}")
    elif candidate.is_symlink():
        raise StageError(f"Refusing symlink --out target: {out_arg!r}")
    out_resolved = candidate.resolve()
    if out_resolved == out_resolved.parent:
        raise StageError(f"Refusing filesystem root --out target: {out_arg!r}")
    for anchor in (root_resolved, Path.cwd().resolve()):
        if out_resolved == anchor or anchor.is_relative_to(out_resolved):
            raise StageError(f"Unsafe --out overlaps protected directory: {out_arg!r}")
    if not raw.is_absolute() and not out_resolved.is_relative_to(root_resolved):
        raise StageError(f"Relative --out escapes repository root: {out_arg!r}")
    for name in PROTECTED_DIRS:
        protected = (root_resolved / name).resolve()
        if out_resolved == protected or out_resolved.is_relative_to(protected) or protected.is_relative_to(out_resolved):
            raise StageError(f"Unsafe --out overlaps protected directory {name!r}: {out_arg!r}")
    if out_resolved.exists() and not out_resolved.is_dir():
        raise StageError(f"--out exists and is not a directory: {out_arg!r}")
    return out_resolved


def _validate_source_tree(src: Path, name: str, root_resolved: Path) -> Path:
    """Verify source directory resolves inside root_resolved and contains zero symlinks."""
    if src.is_symlink() or not src.is_dir():
        raise StageError(f"Required source directory missing or symlinked: {name!r} under {root_resolved}")
    resolved = src.resolve()
    if not resolved.is_relative_to(root_resolved) or resolved == root_resolved:
        raise StageError(f"Source directory {name!r} escapes repository root: {src}")
    for dirpath, dirnames, filenames in os.walk(resolved, followlinks=False):
        cur = Path(dirpath)
        for entry_name in (*dirnames, *filenames):
            entry = cur / entry_name
            if entry.is_symlink():
                raise StageError(f"Symlink rejected in source tree {name!r}: {entry}")
    return resolved


def stage_site(root_resolved: Path, out_dir: Path) -> None:
    """Cleanly stage docs/*, release/, architecture/, and .nojekyll into out_dir."""
    sources = {name: _validate_source_tree(root_resolved / name, name, root_resolved) for name in SOURCE_DIRS}
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    shutil.copytree(sources["docs"], out_dir, dirs_exist_ok=True, symlinks=True)
    shutil.copytree(sources["release"], out_dir / "release", symlinks=True)
    shutil.copytree(sources["architecture"], out_dir / "architecture", symlinks=True)
    (out_dir / ".nojekyll").write_text("", encoding="utf-8")


def _check_html_links(html_path: Path, out_dir: Path) -> list[str]:
    """Return error messages for any broken local relative href/src links in html_path."""
    rel_html = html_path.relative_to(out_dir).as_posix()
    parser = _LinkExtractor()
    parser.feed(html_path.read_text(encoding="utf-8"))
    parser.close()
    errors: list[str] = []
    for attr, raw_val in parser.links:
        val = raw_val.strip()
        if not val or val.startswith("#"):
            continue
        try:
            parsed = urllib.parse.urlsplit(val)
        except ValueError:
            errors.append(f"{rel_html}: malformed {attr}={raw_val!r}")
            continue
        if parsed.scheme or parsed.netloc or not (rel_part := urllib.parse.unquote(parsed.path)):
            continue
        if rel_part.startswith("/"):
            errors.append(f"{rel_html}: non-relative {attr}={raw_val!r}")
            continue
        target = (html_path.parent / rel_part).resolve()
        if not target.is_relative_to(out_dir):
            errors.append(f"{rel_html}: escaping {attr}={raw_val!r}")
        elif not (target.is_file() or (target.is_dir() and (target / "index.html").is_file())):
            errors.append(f"{rel_html}: broken {attr}={raw_val!r}")
    return errors


def check_staged_site(out_dir: Path, docs_dir: Path) -> list[str]:
    """Verify staged HTML/assets exist and have zero broken local relative href/src links."""
    errors = [f"Missing staged {name}" for name in (".nojekyll", "index.html") if not (out_dir / name).is_file()]
    for src_item in sorted(docs_dir.rglob("*")):
        if src_item.is_file() and not (out_dir / (rel := src_item.relative_to(docs_dir))).is_file():
            errors.append(f"Missing staged docs asset: {rel.as_posix()}")
    for html_path in sorted(p for p in out_dir.rglob("*") if p.is_file() and p.suffix.lower() in (".html", ".htm")):
        errors.extend(_check_html_links(html_path, out_dir))
    return errors


def build_parser() -> argparse.ArgumentParser:
    """Build CLI argument parser."""
    parser = argparse.ArgumentParser(description="Stage GitHub Pages preview site into _site/.")
    parser.add_argument("--root", default=".", help="Repository root directory")
    parser.add_argument("--out", default="_site", help="Output staging directory (default: _site)")
    parser.add_argument("--check", action="store_true", help="Verify staged HTML/assets and relative links")
    return parser

def main(argv: list[str] | None = None) -> int:
    """CLI entry point returning 0 on success, 1 on check failure, 2 on error."""
    args = build_parser().parse_args(argv)
    try:
        if not (root_path := Path(args.root)).is_dir():
            raise StageError(f"Root path is not a directory: {args.root!r}")
        root_resolved = root_path.resolve()
        out_dir = _resolve_safe_out(args.out, root_resolved)
        stage_site(root_resolved, out_dir)
        if args.check and (errors := check_staged_site(out_dir, root_resolved / "docs")):
            for err in errors:
                print(f"CHECK FAIL: {err}", file=sys.stderr)
            return 1
    except (StageError, OSError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    print(f"Staged Pages site at {out_dir}" + (" (check passed)" if args.check else ""))
    return 0

if __name__ == "__main__":
    sys.exit(main())
