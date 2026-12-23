#!/usr/bin/env python3
"""Check docs/knowledge/: every relative link leads to a file that exists, and every
L-, W-, R-, K- or H- number that a page uses is defined once.

Reads only this repository. Links to other sites are not tried.
"""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FOLDER = ROOT / "docs" / "knowledge"
LINK = re.compile(r"\]\(([^)\s]+)\)")
NUMBER = re.compile(r"(?<![\w-])([LWRKH]-\d{2})(?!\w)")
# A number is defined in bold, in a heading or in the first cell of a table row.
DEFINED = re.compile(r"^(?:\*\*|#{2,4} |\| )([LWRKH]-\d{2})(?=[. |])", re.M)


def problems(folder=FOLDER):
	found, defined, used = [], {}, []
	for page in sorted(folder.glob("*.md")):
		text = page.read_text(encoding="utf-8")
		for target in LINK.findall(text):
			if re.match(r"[a-z]+:", target) or target.startswith("#"):
				continue
			if not (page.parent / target.split("#")[0]).exists():
				found.append(f"{page.name}: link to a missing file: {target}")
		for number in DEFINED.findall(text):
			if number in defined:
				found.append(f"{page.name}: {number} is already defined in {defined[number]}")
			defined[number] = page.name
		used += [(page.name, number) for number in NUMBER.findall(text)]
	found += sorted({f"{page}: {number} is used but not defined" for page, number in used if number not in defined})
	return found


if __name__ == "__main__":
	faults = problems()
	print("\n".join(faults) or "Knowledge pages: all links and numbers lead somewhere.")
	sys.exit(1 if faults else 0)
