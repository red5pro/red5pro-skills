#!/usr/bin/env python3
"""Audit literal Red5 documentation page references without editing skill files."""

import argparse
from collections import defaultdict
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
from urllib.parse import urlsplit
import xml.etree.ElementTree as ET

URL_RE = re.compile(
    r"""https?://(?:www\.)?red5\.net/docs(?=[/\s#?\x60<>()\[\]{}"']|$)"""
    r"""[^\s<>()\[\]{}"'\x60,]*""",
    re.IGNORECASE,
)


def page_key(url):
    """Compare page paths, ignoring hostname aliases, fragments and query strings."""
    parts = urlsplit(url)
    if parts.scheme not in ("http", "https"):
        return None
    if parts.netloc.lower() not in ("www.red5.net", "red5.net"):
        return None
    path = parts.path.rstrip("/")
    if not (path == "/docs" or path.startswith("/docs/")):
        return None
    return "https://www.red5.net" + path + "/"


def validate_inventory(urls):
    for product in ("red5-pro", "red5-cloud"):
        prefix = f"https://www.red5.net/docs/{product}/"
        if not any(url.startswith(prefix) for url in urls):
            raise ValueError(f"Inventory has no {product} pages; check the sitemap.")


def load_sitemap(path):
    root = ET.parse(path).getroot()
    if root.tag.rsplit("}", 1)[-1] != "urlset":
        raise ValueError("Expected a sitemap URL set, not HTML or a sitemap index.")
    urls = set()
    for entry in root.findall("{*}url"):
        loc = entry.findtext("{*}loc")
        key = page_key(loc.strip()) if loc else None
        if key:
            urls.add(key)
    validate_inventory(urls)
    return urls


def scan_skills(repo):
    tracked = subprocess.check_output(
        ["git", "-C", str(repo), "ls-files", "-z", "--", "skills",
         "README.md", "AGENTS.md"]
    ).decode("utf-8").split("\0")
    references = defaultdict(set)
    for name in filter(None, tracked):
        path = repo / name
        if not path.is_file():
            continue
        try:
            content = path.read_text(encoding="utf-8-sig")
        except UnicodeDecodeError:
            continue  # Ignore binary/non-UTF-8 files.
        for number, line in enumerate(content.splitlines(), 1):
            for match in URL_RE.finditer(line):
                literal = match.group().rstrip(".,;:!?")
                key = page_key(literal)
                if key:
                    references[key].add((name, number, literal))
    if not references:
        raise ValueError("No documentation links found; check the repository path.")
    return references


def probe(url, sitemap):
    """Check a missing page with curl. Return evidence; never edit a reference."""
    curl = shutil.which("curl") or shutil.which("curl.exe")
    if not curl:
        return "UNVERIFIED: curl not installed"
    args = [
        curl, "--silent", "--show-error", "--location",
        "--max-redirs", "5", "--proto", "=https,http",
        "--proto-redir", "=https,http", "--connect-timeout", "10",
        "--max-time", "25", "--output", os.devnull,
        "--write-out", "%{http_code}\t%{url_effective}", "--url", url,
    ]
    try:
        result = subprocess.run(args, capture_output=True, text=True, timeout=30)
        if result.returncode:
            return f"UNVERIFIED: curl exit {result.returncode}"
        code, final_url = result.stdout.strip().split("\t", 1)
        final_key = page_key(final_url)
        if code in ("404", "410"):
            return f"HTTP {code}: missing response; review before removal"
        if code == "200" and final_key != url:
            if final_key in sitemap:
                return f"REDIRECT CANDIDATE: {final_url} (HTTP 200, in sitemap)"
            return f"UNVERIFIED REDIRECT: {final_url} (not in sitemap)"
        if code == "200":
            return "HTTP 200: reachable but not listed in sitemap; review"
        return f"UNVERIFIED: HTTP {code}, final URL {final_url}"
    except (OSError, ValueError, subprocess.TimeoutExpired) as exc:
        return f"UNVERIFIED: {exc}"


def load_baseline(path):
    data = json.loads(path.read_text(encoding="utf-8"))
    if data.get("schema") != 1 or not isinstance(data.get("urls"), list):
        raise ValueError("Invalid baseline snapshot.")
    urls = set(data["urls"])
    if any(not isinstance(url, str) or page_key(url) != url for url in urls):
        raise ValueError("Baseline contains invalid or noncanonical URLs.")
    validate_inventory(urls)
    return urls


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path(__file__).resolve().parent.parent)
    parser.add_argument("--sitemap-file", type=Path, required=True)
    parser.add_argument("--report", type=Path, default=Path("docs-audit.md"))
    parser.add_argument("--baseline", type=Path, help="Previously reviewed inventory JSON")
    parser.add_argument("--snapshot", type=Path, help="Save today's inventory for review")
    parser.add_argument("--check-missing", action="store_true",
                        help="Probe pages absent from the sitemap using curl")
    args = parser.parse_args()
    if args.baseline and args.snapshot and args.baseline.resolve() == args.snapshot.resolve():
        parser.error("Write the new snapshot to a separate file from the baseline.")

    try:
        sitemap = load_sitemap(args.sitemap_file)
        refs = scan_skills(args.repo.resolve())
        missing = sorted(refs.keys() - sitemap)
        lines = [
            "# Red5 documentation reference audit", "",
            f"- Published sitemap URLs: {len(sitemap)}",
            f"- Unique referenced documentation pages: {len(refs)}",
            f"- Referenced pages present in sitemap: {len(refs.keys() & sitemap)}",
            f"- Referenced pages absent from sitemap: {len(missing)}",
            "",
            "Page-level comparison only. Absence is not proof of deletion. "
            "Fragments, query parameters, generated URL patterns, and technical "
            "content or code-example changes are not validated by this audit.",
            "", "## References requiring review", "",
        ]
        if not missing:
            lines.append("None.")
        for url in missing:
            print(f"Checking {url}" if args.check_missing else f"Missing from sitemap: {url}")
            finding = probe(url, sitemap) if args.check_missing else "Not listed; HTTP status not checked."
            lines.extend([f"### {url}", "", finding, ""])
            for filename, line, literal in sorted(refs[url]):
                lines.append(f"- `{filename}:{line}` — {literal}")
            lines.append("")

        lines.extend(["", "## Sitemap changes since baseline", ""])
        if args.baseline:
            previous = load_baseline(args.baseline)
            for title, urls in (
                ("Added URLs (review relevance before adding)", sitemap - previous),
                ("Removed URLs (not proof of deletion)", previous - sitemap),
            ):
                lines.extend([f"### {title}: {len(urls)}", ""])
                lines.extend(f"- {url}" for url in sorted(urls))
                if not urls:
                    lines.append("None.")
                lines.append("")
        else:
            lines.append("No previous baseline supplied; new and removed pages cannot yet be identified.")

        args.report.write_text("\n".join(lines) + "\n", encoding="utf-8")
        if args.snapshot:
            args.snapshot.write_text(
                json.dumps({"schema": 1, "urls": sorted(sitemap)}, indent=2) + "\n",
                encoding="utf-8",
            )
        print(f"Published URLs: {len(sitemap)}")
        print(f"Referenced pages: {len(refs)}")
        print(f"References missing from sitemap: {len(missing)}")
        print(f"Report: {args.report.resolve()}")
        return 0
    except (OSError, ValueError, ET.ParseError, subprocess.CalledProcessError) as exc:
        print(f"Audit could not complete: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
