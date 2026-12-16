#!/usr/bin/env python3
"""Page lint: the three things this repo's page must keep, checked before every land.

This repo is one static page, the front door to the portfolio. It is served to anyone who has
the address and is unlisted: it asks search engines to stay away. Nothing here runs in service,
so there is no unit to test; this lint is the check that stands in. `session land` runs it as a
pre-land gate (`.agents/repository-policy.json`, key `pre_land`), and a finding refuses the land
with exit 1.

The lint started as the one a sibling site repo landed on 2026-12-16 and adds one reading of its
own. This page builds its product cards from a list inside a script block, so most of the words
a visitor reads are script strings, and a glyph can arrive there as a script escape.

What each check guards against:

1. noindex (index.html). A wording or layout edit that drops, comments out or weakens the
   `<meta name="robots" content="noindex, nofollow">` tag would let search engines index a page
   that is meant to stay unlisted. The tag must be a real tag inside <head> (a copy inside an
   HTML comment does nothing) and its content must carry both `noindex` and `nofollow`.

2. Crawlers kept out (robots.txt). An edit that empties the `Disallow` line, moves it under a
   named crawler only, or adds an `Allow` line to the group for every crawler would open the
   site. The group for `User-agent: *` must hold `Disallow: /` and no `Allow` line.

3. No dash, arrow or ellipsis glyph in text the house wrote (index.html and the prose files).
   The house writing rule bans the em dash, en dash, horizontal bar, four arrow glyphs and the
   ellipsis character. An edit can bring one back four ways, and all four are read: the
   character itself, an HTML entity that renders as it (`&mdash;`, `&#8212;`, `&rarr;`), in a
   page's style block a CSS escape (`content:"\\2014"`), and in a page's script block a script
   escape: a backslash, the letter u and the code point, as four hex digits or inside braces.
   The browser turns that into the glyph when the script writes the card. Two backslashes
   before the u are one written backslash, not an escape, and are not a finding.
   Carve-outs, the same as the house rule's: an entity inside a markdown code span or fence is
   shown literally, so it is how a document names one and is allowed; an arrow that opens a line
   inside a fenced block is a list marker for platforms that strip markdown and is allowed.
   Dashes and the ellipsis are never allowed.
   Not read: the session kit's own files under `.agents/` (the kit installer writes them and
   this repo cannot fix them). Handoffs under `.agents/handoffs/` are written here, so they are.

Standard library only, no network, no model call, well under a second. Exit 0 clean, exit 1 on
any finding or on a file the checks need that is missing.

Usage: python3 tools/page_lint.py [--root DIR]
"""
import argparse
import html
import os
import re
import subprocess
import sys
from html.parser import HTMLParser
from pathlib import Path

# The banned glyphs, written as escapes so this file carries none of them. The house keeps one
# table for its own hooks; a public repo cannot read that table, so the eight are repeated here.
BANNED = {
    "\u2014": "em dash",
    "\u2013": "en dash",
    "\u2015": "horizontal bar",
    "\u2192": "right arrow",
    "\u2190": "left arrow",
    "\u2194": "two-way arrow",
    "\u21d2": "double arrow",
    "\u2026": "ellipsis",
}
ARROWS = {"\u2192", "\u2190", "\u2194", "\u21d2"}
PROSE_SUFFIXES = {".md", ".markdown", ".html", ".htm", ".txt"}
HTML_SUFFIXES = {".html", ".htm"}
MARKDOWN_SUFFIXES = {".md", ".markdown"}
KIT_PREFIX = ".agents/"
KIT_WRITTEN_HERE = ".agents/handoffs/"

ENTITY_RE = re.compile(r"&(?:#[0-9]+|#[xX][0-9a-fA-F]+|[A-Za-z][A-Za-z0-9]*);")
CODE_SPAN_RE = re.compile(r"(`+)(.+?)\1")
FENCE_RE = re.compile(r"^\s*(```|~~~)")
CSS_ESCAPE_RE = re.compile(r"\\0*(" + "|".join(f"{ord(g):x}" for g in BANNED) + r")(?![0-9a-fA-F])",
                           re.IGNORECASE)
STYLE_RE = re.compile(r"<style\b[^>]*>(.*?)</style>", re.IGNORECASE | re.DOTALL)
SCRIPT_RE = re.compile(r"<script\b[^>]*>(.*?)</script>", re.IGNORECASE | re.DOTALL)
_HEX = "|".join(f"{ord(g):x}" for g in BANNED)
# A run of backslashes, then the letter u and the code point: four hex digits, or any number of
# leading zeros and the digits inside braces. Only an odd run is an escape. In script source two
# backslashes are one written backslash, so an even run shows the text, not the glyph.
JS_ESCAPE_RE = re.compile(r"(\\+)u(?:(" + _HEX + r")|\{0*(" + _HEX + r")\})", re.IGNORECASE)


class _RobotsMeta(HTMLParser):
    """Collects the content of every real <meta name="robots"> tag and where it sits."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.in_head = False
        self.found = []  # (content, inside_head)

    def handle_starttag(self, tag, attrs):
        if tag == "head":
            self.in_head = True
        elif tag == "meta":
            a = {k.lower(): (v or "") for k, v in attrs}
            if a.get("name", "").strip().lower() == "robots":
                self.found.append((a.get("content", ""), self.in_head))

    handle_startendtag = handle_starttag

    def handle_endtag(self, tag):
        if tag == "head":
            self.in_head = False


def check_noindex(root: Path):
    """Findings for check 1: the page must tell search engines to stay away."""
    page = root / "index.html"
    if not page.is_file():
        return ["index.html: missing, so the noindex tag cannot be checked"]
    parser = _RobotsMeta()
    parser.feed(page.read_text(encoding="utf-8"))
    in_head = [content for content, head in parser.found if head]
    if not in_head:
        where = " (one sits outside <head>, where crawlers may not read it)" if parser.found else ""
        return ['index.html: no <meta name="robots"> tag inside <head>' + where
                + '; the page is unlisted and must carry content="noindex, nofollow"']
    out = []
    for content in in_head:
        words = {w.strip().lower() for w in content.split(",")}
        lost = [w for w in ("noindex", "nofollow") if w not in words]
        if lost:
            out.append(f'index.html: <meta name="robots" content="{content}"> is missing '
                       + " and ".join(lost))
    return out


def check_robots_txt(root: Path):
    """Findings for check 2: the group for every crawler must disallow the whole site."""
    path = root / "robots.txt"
    if not path.is_file():
        return ["robots.txt: missing, so crawlers are not told to stay out"]
    groups = []  # each: {"agents": [...], "rules": [(field, value)]}
    current = None
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.split("#", 1)[0].strip()
        if ":" not in line:
            continue
        field, value = (part.strip() for part in line.split(":", 1))
        field = field.lower()
        if field == "user-agent":
            if current is None or current["rules"]:
                current = {"agents": [], "rules": []}
                groups.append(current)
            current["agents"].append(value.lower())
        elif field in ("disallow", "allow") and current is not None:
            current["rules"].append((field, value))
    star = [g for g in groups if "*" in g["agents"]]
    if not star:
        return ["robots.txt: no group for `User-agent: *`, so most crawlers have no rule at all"]
    out = []
    rules = [rule for g in star for rule in g["rules"]]
    if ("disallow", "/") not in rules:
        out.append("robots.txt: the `User-agent: *` group has no `Disallow: /` line")
    for field, value in rules:
        if field == "allow" and value:
            out.append(f"robots.txt: the `User-agent: *` group has `Allow: {value}`, which opens "
                       "part of a site that is meant to stay unlisted")
    return out


def _line_of(text: str, index: int) -> int:
    return text.count("\n", 0, index) + 1


def _markdown_findings(text: str):
    """(line, what) for a markdown file: glyphs anywhere bar the list-marker carve-out, and
    entities that render (outside code spans and fences)."""
    out = []
    in_fence = False
    for number, line in enumerate(text.splitlines(), 1):
        if FENCE_RE.match(line):
            in_fence = not in_fence
            continue
        scan = line
        if in_fence:
            stripped = line.lstrip()
            if stripped[:1] in ARROWS:  # a list marker for a platform that strips markdown
                scan = stripped[1:]
        for ch in scan:
            if ch in BANNED:
                out.append((number, BANNED[ch]))
        if not in_fence:
            for match in ENTITY_RE.finditer(CODE_SPAN_RE.sub("", line)):
                rendered = html.unescape(match.group(0))
                if rendered in BANNED:
                    out.append((number, f"{BANNED[rendered]} written as {match.group(0)}"))
    return out


def _html_findings(text: str):
    """(line, what) for an HTML file: glyphs, entities that render as them, CSS escapes inside
    a style block, and script escapes inside a script block."""
    out = []
    for number, line in enumerate(text.splitlines(), 1):
        for ch in line:
            if ch in BANNED:
                out.append((number, BANNED[ch]))
        for match in ENTITY_RE.finditer(line):
            rendered = html.unescape(match.group(0))
            if rendered in BANNED:
                out.append((number, f"{BANNED[rendered]} written as {match.group(0)}"))
    for block in STYLE_RE.finditer(text):
        for match in CSS_ESCAPE_RE.finditer(block.group(1)):
            glyph = chr(int(match.group(1), 16))
            line = _line_of(text, block.start(1) + match.start())
            out.append((line, f"{BANNED[glyph]} written as the CSS escape {match.group(0)}"))
    for block in SCRIPT_RE.finditer(text):
        for match in JS_ESCAPE_RE.finditer(block.group(1)):
            slashes = match.group(1)
            if len(slashes) % 2 == 0:  # an even run is written backslashes, not an escape
                continue
            glyph = chr(int(match.group(2) or match.group(3), 16))
            line = _line_of(text, block.start(1) + match.start())
            shown = slashes[-1] + match.group(0)[len(slashes):]
            out.append((line, f"{BANNED[glyph]} written as the script escape {shown}"))
    return sorted(out)


def _plain_findings(text: str):
    return [(number, BANNED[ch]) for number, line in enumerate(text.splitlines(), 1)
            for ch in line if ch in BANNED]


def prose_files(root: Path):
    """The prose files the glyph check reads, as posix paths relative to root: what git tracks
    or would track (so a file not yet committed is read too), or every file when root is not
    in a git checkout. The kit's own files are left out; handoffs are kept."""
    listed = subprocess.run(["git", "-C", str(root), "ls-files", "-z", "--cached", "--others",
                             "--exclude-standard"], capture_output=True)
    if listed.returncode == 0:
        names = [n for n in listed.stdout.decode("utf-8", "replace").split("\0") if n]
    else:
        names = []
        for folder, dirs, files in os.walk(root):
            dirs[:] = [d for d in dirs if d != ".git"]
            for name in files:
                names.append((Path(folder) / name).relative_to(root).as_posix())
    keep = []
    for name in sorted(set(names)):
        if Path(name).suffix.lower() not in PROSE_SUFFIXES:
            continue
        if name.startswith(KIT_PREFIX) and not name.startswith(KIT_WRITTEN_HERE):
            continue
        if (root / name).is_file():
            keep.append(name)
    return keep


def check_glyphs(root: Path):
    """Findings for check 3, one per glyph found, as `file:line: what`."""
    files = prose_files(root)
    if not files:
        return ["glyph check: found no prose file to read, and a check that reads nothing proves nothing"]
    out = []
    for name in files:
        try:
            text = (root / name).read_text(encoding="utf-8")
        except UnicodeDecodeError:
            out.append(f"{name}: not valid UTF-8, so it cannot be read for glyphs")
            continue
        suffix = Path(name).suffix.lower()
        if suffix in HTML_SUFFIXES:
            found = _html_findings(text)
        elif suffix in MARKDOWN_SUFFIXES:
            found = _markdown_findings(text)
        else:
            found = _plain_findings(text)
        out.extend(f"{name}:{line}: {what}" for line, what in found)
    return out


def lint(root: Path):
    """Every finding for the tree at root, in check order. An empty list is a clean page."""
    return check_noindex(root) + check_robots_txt(root) + check_glyphs(root)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Lint the page: noindex, robots.txt, banned glyphs.")
    parser.add_argument("--root", default=str(Path(__file__).resolve().parents[1]),
                        help="the repo folder to read (default: the one this script sits in)")
    args = parser.parse_args(argv)
    root = Path(args.root).resolve()
    findings = lint(root)
    if findings:
        for finding in findings:
            print(f"page lint: {finding}")
        print(f"page lint: {len(findings)} finding(s); the land is refused until they are fixed")
        return 1
    print(f"page lint ok: noindex tag present, robots.txt keeps every crawler out, "
          f"{len(prose_files(root))} prose file(s) carry no banned glyph")
    return 0


if __name__ == "__main__":
    sys.exit(main())
