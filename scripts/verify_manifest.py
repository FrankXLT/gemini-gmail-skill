#!/usr/bin/env python3
"""Verify local files and SHA-256 checksums against manifest.json (WF-01)."""

from __future__ import annotations

import argparse
import hashlib
import http.client
import ipaddress
import json
import os
import re
import socket
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path, PurePosixPath
from typing import Any

CHUNK_SIZE = 65536
MAX_REMOTE_BYTES = 2 * 1024 * 1024
REMOTE_TIMEOUT_SECONDS = 10
STRICT_DIRS = ("skills", "schemas", "examples")
METADATA_FIELDS = ("version", "schema_version", "release_date")
HEX64_RE = re.compile(r"^[0-9a-fA-F]{64}$")
DRIVE_PREFIX_RE = re.compile(r"^[A-Za-z]:")


class ManifestError(Exception):
    """Raised on invalid CLI inputs, manifest structure, path safety, or fetch errors."""


def _is_global_ip(raw_ip: str) -> bool:
    """Return True only when raw_ip parses as a globally routable IP without scope ID."""
    addr = ipaddress.ip_address(raw_ip)
    if not addr.is_global or (isinstance(addr, ipaddress.IPv6Address) and addr.scope_id is not None):
        return False
    mapped = getattr(addr, "ipv4_mapped", None)
    return True if mapped is None else mapped.is_global

def _check_host_global(hostname: str) -> None:
    """Ensure hostname is a global IP literal or resolves only to global IPs."""
    try:
        if not _is_global_ip(hostname):
            raise ManifestError(f"Remote host IP is not globally routable: {hostname!r}")
        return
    except ValueError:
        pass
    try:
        infos = socket.getaddrinfo(hostname, None)
    except socket.gaierror as exc:
        raise ManifestError(f"Failed to resolve remote host {hostname!r}: {exc}") from exc
    if not infos:
        raise ManifestError(f"Remote host resolved to no addresses: {hostname!r}")
    for info in infos:
        raw_ip = str(info[4][0]).split("%", 1)[0]
        try:
            is_global = _is_global_ip(raw_ip)
        except ValueError as exc:
            raise ManifestError(f"Invalid resolved IP for {hostname!r}: {raw_ip!r}") from exc
        if not is_global:
            raise ManifestError(f"Remote host {hostname!r} resolved to non-global IP: {raw_ip!r}")

def _validate_remote_url(url: str) -> urllib.parse.SplitResult:
    """Validate that url uses HTTPS, has no credentials, and targets a global host."""
    try:
        parsed = urllib.parse.urlsplit(url)
    except ValueError as exc:
        raise ManifestError(f"Invalid remote URL {url!r}: {exc}") from exc
    if parsed.scheme.lower() != "https" or not parsed.hostname:
        raise ManifestError(f"Remote URL must use https:// with a valid host: {url!r}")
    if parsed.username is not None or parsed.password is not None:
        raise ManifestError(f"Remote URL must not include credentials: {url!r}")
    try:
        _ = parsed.port
    except ValueError as exc:
        raise ManifestError(f"Invalid port in remote URL {url!r}: {exc}") from exc
    _check_host_global(parsed.hostname)
    return parsed

class _HttpsOnlyRedirectHandler(urllib.request.HTTPRedirectHandler):
    """Reject HTTP redirects to non-HTTPS, credentialed, or non-global targets."""

    def redirect_request(self, req: urllib.request.Request, fp: Any, code: int, msg: str, headers: Any, newurl: str) -> urllib.request.Request | None:
        target = urllib.parse.urljoin(req.full_url, newurl)
        try:
            _validate_remote_url(target)
        except ManifestError as exc:
            raise ManifestError(f"Rejected redirect target {target!r}: {exc}") from exc
        return super().redirect_request(req, fp, code, msg, headers, newurl)

def _no_duplicate_keys(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    """Reject duplicate JSON object keys during parsing."""
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ManifestError(f"Duplicate JSON key in manifest: {key!r}")
        result[key] = value
    return result

def validate_relpath_syntax(raw_path: object) -> PurePosixPath:
    """Validate that a manifest path is a safe relative POSIX path."""
    if not isinstance(raw_path, str) or not raw_path:
        raise ManifestError("Manifest file path must be a non-empty string.")
    if "\\" in raw_path or any(ord(ch) < 32 for ch in raw_path):
        raise ManifestError(f"Unsafe character in manifest path: {raw_path!r}")
    if DRIVE_PREFIX_RE.match(raw_path) or raw_path.startswith("/") or os.path.isabs(raw_path):
        raise ManifestError(f"Absolute or drive-prefixed manifest path rejected: {raw_path!r}")
    posix = PurePosixPath(raw_path)
    if posix.is_absolute() or any(part in ("", ".", "..") for part in raw_path.split("/")):
        raise ManifestError(f"Unsafe path component in manifest path: {raw_path!r}")
    return posix

def _resolve_strict_child(path: Path, root_resolved: Path, context: str) -> Path:
    """Resolve path and verify it stays strictly beneath root_resolved."""
    try:
        resolved = path.resolve()
    except OSError as exc:
        raise ManifestError(f"Failed to resolve {context}: {exc}") from exc
    if not resolved.is_relative_to(root_resolved) or resolved == root_resolved:
        raise ManifestError(f"Path escapes repository root ({context}): {path}")
    return resolved

def resolve_safe_path(raw_path: str, root_resolved: Path) -> Path:
    """Resolve a validated manifest relative path strictly beneath root_resolved."""
    posix = validate_relpath_syntax(raw_path)
    curr = root_resolved
    for part in posix.parts[:-1]:
        curr = curr / part
        try:
            if curr.is_symlink():
                raise ManifestError(f"Symlink parent directory rejected for {raw_path!r}")
        except OSError as exc:
            raise ManifestError(f"Failed to inspect parent directory for {raw_path!r}: {exc}") from exc
        _resolve_strict_child(curr, root_resolved, f"parent of {raw_path!r}")
    candidate = root_resolved / posix
    resolved = _resolve_strict_child(candidate, root_resolved, repr(raw_path))
    try:
        if candidate.is_symlink():
            raise ManifestError(f"Symlink manifest target rejected: {raw_path!r}")
    except OSError as exc:
        raise ManifestError(f"Failed to inspect path {raw_path!r}: {exc}") from exc
    return resolved

def normalize_sha256(value: object, path_label: str) -> str:
    """Validate a 64-character hex SHA-256 digest and normalize to lowercase."""
    if not isinstance(value, str) or not HEX64_RE.fullmatch(value):
        raise ManifestError(f"Invalid SHA-256 digest for {path_label!r}.")
    return value.lower()

def _parse_manifest_object(data: object) -> tuple[dict[str, Any], dict[str, str], dict[str, int]]:
    """Parse manifest metadata, {path: sha256} map, and optional {path: bytes} sizes."""
    if not isinstance(data, dict):
        raise ManifestError("Manifest root must be a JSON object.")
    raw_files = data.get("files")
    if isinstance(raw_files, list):
        if any(not isinstance(e, dict) for e in raw_files):
            raise ManifestError("List entries in manifest 'files' must be objects.")
        entries = ((e.get("path"), e.get("sha256"), e.get("bytes")) for e in raw_files)
    elif isinstance(raw_files, dict):
        entries = (
            (k, v.get("sha256") if isinstance(v, dict) else v, v.get("bytes") if isinstance(v, dict) else None)
            for k, v in raw_files.items()
        )
    else:
        raise ManifestError("Manifest 'files' must be a list or object.")
    parsed_files: dict[str, str] = {}
    expected_sizes: dict[str, int] = {}
    for raw_path, raw_sha, raw_bytes in entries:
        rel = str(validate_relpath_syntax(raw_path))
        if rel in parsed_files:
            raise ManifestError(f"Duplicate manifest file entry: {rel!r}")
        parsed_files[rel] = normalize_sha256(raw_sha, rel)
        if raw_bytes is not None:
            if isinstance(raw_bytes, bool) or not isinstance(raw_bytes, int) or raw_bytes < 0:
                raise ManifestError(f"Invalid byte size for {rel!r}.")
            expected_sizes[rel] = raw_bytes
    if not parsed_files:
        raise ManifestError("Manifest 'files' must not be empty")
    return {f: data.get(f) for f in METADATA_FIELDS}, parsed_files, expected_sizes

def parse_manifest_data(data: object) -> tuple[dict[str, Any], dict[str, str]]:
    """Parse manifest metadata and normalized {path: sha256} map."""
    meta, parsed_files, _ = _parse_manifest_object(data)
    return meta, parsed_files

def _parse_manifest_bytes_bundle(raw_bytes: bytes, source: str) -> tuple[dict[str, Any], dict[str, str], dict[str, int]]:
    """Decode UTF-8 manifest JSON bytes, rejecting duplicate keys."""
    try:
        data = json.loads(raw_bytes.decode("utf-8"), object_pairs_hook=_no_duplicate_keys)
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ManifestError(f"Invalid manifest JSON from {source}: {exc}") from exc
    return _parse_manifest_object(data)

def _load_local_manifest_bundle(manifest_path: Path) -> tuple[dict[str, Any], dict[str, str], dict[str, int]]:
    """Read and parse a local manifest.json file with a strict size cap."""
    try:
        with manifest_path.open("rb") as handle:
            raw_bytes = handle.read(MAX_REMOTE_BYTES + 1)
    except OSError as exc:
        raise ManifestError(f"Failed to load manifest {manifest_path}: {exc}") from exc
    if len(raw_bytes) > MAX_REMOTE_BYTES:
        raise ManifestError(f"Local manifest exceeds 2 MiB size limit: {manifest_path}")
    return _parse_manifest_bytes_bundle(raw_bytes, str(manifest_path))

def load_local_manifest(manifest_path: Path) -> tuple[dict[str, Any], dict[str, str]]:
    """Read and parse a local manifest.json file returning metadata and {path: sha256}."""
    meta, parsed_files, _ = _load_local_manifest_bundle(manifest_path)
    return meta, parsed_files

def _read_bounded_response(response: Any) -> bytes:
    """Read an HTTP response in chunks with strict byte-size and wall-clock limits."""
    deadline = time.monotonic() + REMOTE_TIMEOUT_SECONDS
    chunks: list[bytes] = []
    total = 0
    while True:
        chunk = response.read(min(CHUNK_SIZE, MAX_REMOTE_BYTES - total + 1))
        if time.monotonic() > deadline:
            raise ManifestError("Remote manifest download exceeded timeout.")
        if not chunk:
            break
        total += len(chunk)
        if total > MAX_REMOTE_BYTES:
            raise ManifestError("Remote manifest exceeds 2 MiB size limit.")
        chunks.append(chunk)
    return b"".join(chunks)

def fetch_remote_manifest(url: str) -> tuple[dict[str, Any], dict[str, str]]:
    """Fetch and parse a remote manifest.json over HTTPS with strict bounds."""
    _validate_remote_url(url)
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), _HttpsOnlyRedirectHandler())
    request = urllib.request.Request(url, headers={"Accept": "application/json"})
    try:
        with opener.open(request, timeout=REMOTE_TIMEOUT_SECONDS) as response:
            content_len = (response.headers.get("Content-Length") or "").strip()
            if content_len.isascii() and content_len.isdigit():
                try:
                    if int(content_len) > MAX_REMOTE_BYTES:
                        raise ManifestError("Remote manifest exceeds 2 MiB size limit.")
                except ValueError as exc:
                    raise ManifestError("Invalid Content-Length header in remote response.") from exc
            raw_bytes = _read_bounded_response(response)
    except ManifestError:
        raise
    except (urllib.error.URLError, http.client.HTTPException, OSError, TimeoutError) as exc:
        raise ManifestError(f"Failed to fetch remote manifest: {exc}") from exc
    meta, files, _ = _parse_manifest_bytes_bundle(raw_bytes, url)
    return meta, files

def sha256_file(path: Path) -> str:
    """Compute lowercase SHA-256 hex digest using 65536-byte streaming reads."""
    digest = hashlib.sha256()
    try:
        if path.is_symlink():
            raise ManifestError(f"Refusing to hash symlink: {path}")
        with path.open("rb") as handle:
            while chunk := handle.read(CHUNK_SIZE):
                digest.update(chunk)
    except OSError as exc:
        raise ManifestError(f"Failed to read file {path}: {exc}") from exc
    return digest.hexdigest()

def verify_local_files(
    root_resolved: Path, expected_files: dict[str, str], expected_bytes: dict[str, int] | None = None
) -> dict[str, Any]:
    """Verify existence, SHA-256 digests, and optional byte sizes for all manifest files."""
    missing: list[str] = []
    mismatched: list[dict[str, str]] = []
    verified = 0
    for rel_path, expected_sha in sorted(expected_files.items()):
        resolved = resolve_safe_path(rel_path, root_resolved)
        try:
            if not (resolved.exists() and resolved.is_file()):
                missing.append(rel_path)
                continue
            actual_size = resolved.stat().st_size
        except OSError as exc:
            raise ManifestError(f"Failed to stat file {rel_path!r}: {exc}") from exc
        actual_sha = sha256_file(resolved)
        exp_size = expected_bytes.get(rel_path) if expected_bytes else None
        if actual_sha != expected_sha or (exp_size is not None and actual_size != exp_size):
            entry = {"path": rel_path, "expected": expected_sha, "actual": actual_sha}
            if exp_size is not None and actual_size != exp_size:
                entry["expected_bytes"] = str(exp_size)
                entry["actual_bytes"] = str(actual_size)
            mismatched.append(entry)
        else:
            verified += 1
    return {"checked": len(expected_files), "verified": verified, "missing": missing, "mismatched": mismatched}

def _raise_walk_error(exc: OSError) -> None:
    raise ManifestError(f"Unreadable directory during strict scan: {exc}") from exc

def _validate_strict_dir(root_resolved: Path, rel_dir: str) -> Path | None:
    """Validate every prefix of rel_dir stays strictly beneath root_resolved."""
    curr = root_resolved
    for part in PurePosixPath(rel_dir).parts:
        try:
            exists_or_link = (curr := curr / part).is_symlink() or curr.exists()
        except OSError as exc:
            raise ManifestError(f"Unreadable strict directory {rel_dir!r}: {exc}") from exc
        if not exists_or_link:
            return None
        _resolve_strict_child(curr, root_resolved, f"strict dir {rel_dir!r}")
    return curr

def find_unexpected_files(root_resolved: Path, expected_files: dict[str, str]) -> list[str]:
    """Find unexpected files/subdirs under STRICT_DIRS (and release root) absent from manifest."""
    unexpected: list[str] = []
    for rel_dir in STRICT_DIRS:
        if (base_dir := _validate_strict_dir(root_resolved, rel_dir)) is None:
            continue
        for dirpath, dirnames, filenames in os.walk(base_dir, followlinks=False, onerror=_raise_walk_error):
            current = Path(dirpath)
            entries = (*filenames, *(d for d in dirnames if (current / d).is_symlink()))
            for name in entries:
                entry = current / name
                _resolve_strict_child(entry, root_resolved, f"strict entry {entry}")
                rel_posix = entry.relative_to(root_resolved).as_posix()
                if rel_posix not in expected_files:
                    unexpected.append(rel_posix)
    if root_resolved.name == "release":
        try:
            top_entries = list(root_resolved.iterdir())
        except OSError as exc:
            raise ManifestError(f"Unreadable release directory during strict scan: {exc}") from exc
        for entry in top_entries:
            if entry.name == "manifest.json":
                continue
            if entry.is_dir() and entry.name in STRICT_DIRS and not entry.is_symlink():
                continue
            _resolve_strict_child(entry, root_resolved, f"strict entry {entry}")
            rel_posix = entry.relative_to(root_resolved).as_posix()
            if rel_posix not in expected_files:
                unexpected.append(rel_posix)
    return sorted(unexpected)

def compare_manifests(
    local_meta: dict[str, Any], local_files: dict[str, str], remote_meta: dict[str, Any], remote_files: dict[str, str]
) -> dict[str, Any]:
    """Compare local and remote manifest metadata and per-file SHA-256 maps."""
    local_keys, remote_keys = set(local_files), set(remote_files)
    return {
        "version_drift": {
            f: {"local": local_meta.get(f), "remote": remote_meta.get(f)}
            for f in METADATA_FIELDS if local_meta.get(f) != remote_meta.get(f)
        },
        "added_remote": sorted(remote_keys - local_keys),
        "removed_remote": sorted(local_keys - remote_keys),
        "changed_remote": sorted(k for k in (local_keys & remote_keys) if local_files[k] != remote_files[k]),
    }

def _resolve_manifest_arg(manifest_arg: str, root_resolved: Path) -> Path:
    candidate = Path(manifest_arg)
    if candidate.is_absolute():
        return candidate
    resolved = _resolve_strict_child(root_resolved / candidate, root_resolved, f"manifest {manifest_arg!r}")
    if not resolved.is_file():
        raise ManifestError(f"Manifest file not found under root: {manifest_arg!r}")
    return resolved

def _emit_report(report: dict[str, Any], as_json: bool) -> None:
    if as_json:
        print(json.dumps(report, indent=2, sort_keys=True))
        return
    if report["status"] == "error":
        print(f"ERROR: {report['error']}", file=sys.stderr)
        return
    print(f"Manifest verification: {report['status'].upper()} ({report['verified']}/{report['checked']} verified)")
    for label, key in (("Missing", "missing"), ("Unexpected", "unexpected")):
        if report[key]:
            print(f"{label}: {', '.join(report[key])}")
    for item in report["mismatched"]:
        print(f"Mismatch: {item['path']} (expected {item['expected']}, got {item['actual']})")
    remote = report.get("remote")
    if remote and any(remote.values()):
        print(f"Remote drift: {json.dumps(remote, sort_keys=True)}")

def build_parser() -> argparse.ArgumentParser:
    """Build CLI argument parser."""
    parser = argparse.ArgumentParser(description="Verify files and SHA-256 checksums against manifest.json.")
    parser.add_argument("--manifest", default="release/manifest.json", help="Path to manifest.json")
    parser.add_argument("--root", default=None, help="Root directory (defaults to manifest parent when omitted)")
    parser.add_argument("--remote-url", default=None, help="Optional HTTPS remote manifest URL")
    parser.add_argument("--strict", action="store_true", help="Fail on unexpected files in strict directories")
    parser.add_argument("--json", action="store_true", help="Emit a single JSON report object")
    return parser

def main(argv: list[str] | None = None) -> int:
    """CLI entry point returning 0 (pass), 1 (verification/drift fail), or 2 (error)."""
    try:
        args = build_parser().parse_args(argv)
    except SystemExit as exc:
        return 0 if exc.code in (None, 0) else 2
    try:
        if args.root is None:
            try:
                manifest_path = Path(args.manifest).resolve()
            except OSError as exc:
                raise ManifestError(f"Failed to resolve manifest path {args.manifest!r}: {exc}") from exc
            if not manifest_path.is_file():
                raise ManifestError(f"Manifest file not found: {args.manifest!r}")
            root_resolved = manifest_path.parent
        else:
            if not (root_path := Path(args.root)).is_dir():
                raise ManifestError(f"Root path is not a directory: {args.root!r}")
            root_resolved = root_path.resolve()
            manifest_path = _resolve_manifest_arg(args.manifest, root_resolved)
        local_meta, local_files, local_sizes = _load_local_manifest_bundle(manifest_path)
        local_res = verify_local_files(root_resolved, local_files, expected_bytes=local_sizes)
        unexpected = find_unexpected_files(root_resolved, local_files) if args.strict else []
        remote_res = None
        if args.remote_url is not None:
            remote_meta, remote_files = fetch_remote_manifest(args.remote_url)
            remote_res = compare_manifests(local_meta, local_files, remote_meta, remote_files)
    except ManifestError as exc:
        _emit_report({"status": "error", "error": str(exc)}, args.json)
        return 2
    passed = not (local_res["missing"] or local_res["mismatched"] or unexpected or (remote_res and any(remote_res.values())))
    _emit_report({"status": "pass" if passed else "fail", **local_res, "unexpected": unexpected, "remote": remote_res}, args.json)
    return 0 if passed else 1

if __name__ == "__main__":
    sys.exit(main())
