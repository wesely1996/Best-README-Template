#!/usr/bin/env python3
"""Check the Markdown docs: page length and relative links.

- Every .md page stays under MAX_LINES lines.
- Every relative link ([text](path), [text](path#heading), [text](#heading),
  and reference links [id]: path) points at an existing file, and the heading
  exists in that file when one is given.

Run from anywhere: python3 tools/check_docs.py
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MAX_LINES = 400
SKIP_DIRS = {".git", "node_modules", "build", "dist", "out", ".venv", "coverage"}

INLINE_LINK = re.compile(r"!?\[[^\]]*\]\(\s*<?([^)\s>]+)>?(?:\s+\"[^\"]*\")?\s*\)")
REF_LINK = re.compile(r"^\s{0,3}\[[^\]]+\]:\s*<?(\S+?)>?(?:\s+.*)?$", re.MULTILINE)
HTML_LINK = re.compile(r"""<(?:a|img)\b[^>]*?\b(?:href|src)\s*=\s*["']([^"']+)["']""", re.IGNORECASE)
HEADING = re.compile(r"^#{1,6}\s+(.*?)\s*#*\s*$", re.MULTILINE)
HTML_ANCHOR = re.compile(r"""<a\b[^>]*\b(?:name|id)\s*=\s*["']([^"']+)["']""", re.IGNORECASE)
CODE_FENCE = re.compile(r"^(```|~~~).*?^\1", re.MULTILINE | re.DOTALL)
INLINE_CODE = re.compile(r"`[^`\n]*`")


def slug(text: str) -> str:
    """GitHub's heading anchor: lower case, punctuation dropped, spaces to hyphens."""
    text = re.sub(r"<[^>]+>", "", text)          # inline HTML
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)  # links keep their text
    text = text.strip().lower()
    text = re.sub(r"[^\w\- ]", "", text)
    return text.replace(" ", "-")


def anchors(path: Path, cache: dict) -> set:
    if path not in cache:
        body = CODE_FENCE.sub("", path.read_text(encoding="utf-8"))
        seen: dict = {}
        found = set(HTML_ANCHOR.findall(body))
        for heading in HEADING.findall(body):
            base = slug(heading)
            n = seen.get(base, 0)
            found.add(base if n == 0 else f"{base}-{n}")
            seen[base] = n + 1
        cache[path] = found
    return cache[path]


def pages():
    for path in sorted(ROOT.rglob("*.md")):
        if not SKIP_DIRS.intersection(path.relative_to(ROOT).parts):
            yield path


def main() -> int:
    errors = []
    cache: dict = {}
    for page in pages():
        rel = page.relative_to(ROOT)
        text = page.read_text(encoding="utf-8")
        lines = text.count("\n") + 1
        if lines > MAX_LINES:
            errors.append(f"{rel}: {lines} lines, over the {MAX_LINES}-line limit; split the page")
        body = INLINE_CODE.sub("", CODE_FENCE.sub("", text))
        targets = INLINE_LINK.findall(body) + REF_LINK.findall(body) + HTML_LINK.findall(body)
        for target in targets:
            if re.match(r"^[a-z][a-z0-9+.-]*:", target, re.IGNORECASE) or target.startswith("//"):
                continue  # http:, https:, mailto: and other external links
            file_part, _, heading = target.partition("#")
            dest = page if not file_part else (page.parent / file_part).resolve()
            if not dest.exists():
                errors.append(f"{rel}: link to missing file '{target}'")
                continue
            if heading and dest.suffix == ".md" and heading.lower() not in anchors(dest, cache):
                errors.append(f"{rel}: link to missing heading '{target}'")
    for error in errors:
        print(f"✖ {error}")
    if errors:
        return 1
    print("Docs OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
