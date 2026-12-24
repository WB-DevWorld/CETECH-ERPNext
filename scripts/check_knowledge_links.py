#!/usr/bin/env python3
"""Check the documents of this repository:

- every relative link in every Markdown file leads to a file or folder that exists, and to a
  heading that exists when it names one;
- every L-, W-, R-, K- or H- number that a page in docs/knowledge/ uses is defined once;
- every Markdown file is named in PROJECT_KNOWLEDGE_INDEX.md, so that nothing gets lost.

Reads only this repository. Links to other sites are not tried.
"""

import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FOLDER = ROOT / "docs" / "knowledge"
INDEX = ROOT / "PROJECT_KNOWLEDGE_INDEX.md"
LINK = re.compile(r"\]\(([^)\s]+)\)")
CODE = re.compile(r"^(```|~~~).*?^\1", re.M | re.S)
HEADING = re.compile(r"^#{1,6} +(.+?) *#*$", re.M)
NUMBER = re.compile(r"(?<![\w-])([LWRKH]-\d{2})(?!\w)")
# A number is defined in bold, in a heading or in the first cell of a table row.
DEFINED = re.compile(r"^(?:\*\*|#{2,4} |\| )([LWRKH]-\d{2})(?=[. |])", re.M)


def pages():
	listed = subprocess.run(
		["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard", "*.md"],
		cwd=ROOT, capture_output=True, text=True, check=True,
	).stdout.split("\0")
	return sorted(ROOT / name for name in listed if name and (ROOT / name).is_file())


def anchors(text):
	"""The names GitHub gives to the headings of a page."""
	seen, names = {}, set()
	for heading in HEADING.findall(CODE.sub("", text)):
		heading = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", heading)
		name = re.sub(r"[^\w\- ]", "", heading.lower()).replace(" ", "-")
		count = seen.get(name, 0)
		seen[name] = count + 1
		names.add(f"{name}-{count}" if count else name)
	return names


def links(page, text):
	for target in LINK.findall(CODE.sub("", text)):
		if re.match(r"[a-z]+:", target):
			continue
		path, _, anchor = target.partition("#")
		yield target, ((page.parent / path).resolve() if path else page), anchor


def link_problems(files):
	found = []
	for page in files:
		name = page.relative_to(ROOT)
		for target, goal, anchor in links(page, page.read_text(encoding="utf-8")):
			if not goal.exists():
				found.append(f"{name}: link to a missing file: {target}")
			elif anchor and goal.suffix == ".md" and anchor not in anchors(goal.read_text(encoding="utf-8")):
				found.append(f"{name}: link to a missing heading: {target}")
	return found


def number_problems(folder=FOLDER):
	found, defined, used = [], {}, []
	for page in sorted(folder.glob("*.md")):
		text = page.read_text(encoding="utf-8")
		for number in DEFINED.findall(text):
			if number in defined:
				found.append(f"{page.name}: {number} is already defined in {defined[number]}")
			defined[number] = page.name
		used += [(page.name, number) for number in NUMBER.findall(text)]
	return found + sorted({f"{page}: {number} is used but not defined" for page, number in used if number not in defined})


def index_problems(files):
	named = {goal for _, goal, _ in links(INDEX, INDEX.read_text(encoding="utf-8"))}
	return [
		f"{page.relative_to(ROOT)}: not named in {INDEX.name}"
		for page in files
		if page != INDEX and page.resolve() not in named
	]


def problems():
	files = pages()
	return link_problems(files) + number_problems() + index_problems(files)


if __name__ == "__main__":
	faults = problems()
	print("\n".join(faults) or "Documents: all links and numbers lead somewhere, and the index names every page.")
	sys.exit(1 if faults else 0)
