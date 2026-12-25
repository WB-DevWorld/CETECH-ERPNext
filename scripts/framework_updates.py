#!/usr/bin/env python3
"""Compare the versions this repository pins with the newest ones upstream, and write the list.

	framework_updates.py            print the list
	framework_updates.py --issue    open the one issue that holds it, or bring it up to date (needs `gh`)

It reads base/full/APPS and the Frappe apps in release/manifests/candidate.json, and asks GitHub for each
app's tags. It stays inside the major version that is pinned: Frappe 16 is compared with Frappe 16. It
changes no pin, builds nothing and starts nothing. What to do with the list: docs/runbooks/MONTHLY_UPDATE.md.

Run each month by .github/workflows/framework-updates.yml. This repository is public, so the list holds
version numbers and links only.
"""

import argparse
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TITLE = "Monthly look: newer versions of Frappe and its apps"
RELEASE = re.compile(r"refs/tags/v(\d+)\.(\d+)\.(\d+)(\^\{\})?$")


def pins():
	"""[(app, version, commit, repository)] in the order of the base, then the apps of the manifest."""
	found = []
	for line in (ROOT / "base/full/APPS").read_text().splitlines():
		if line.strip() and not line.startswith("#"):
			app, version, commit, repository = line.split()
			found.append((app, version, commit, repository))
	manifest = json.loads((ROOT / "release/manifests/candidate.json").read_text())
	for app, spec in manifest.get("frappe_apps", {}).items():
		found.append((app, spec["version"], spec["commit"], spec["repository"], spec["branch"]))
	return found


def remote(repository, *patterns):
	"""{name of a tag or branch: commit}, asked of GitHub."""
	done = subprocess.run(
		["git", "ls-remote", f"https://github.com/{repository}", *patterns],
		capture_output=True, text=True, check=True, timeout=120,
	)
	return {name: commit for commit, name in (line.split("\t") for line in done.stdout.splitlines())}


def newest(refs, major):
	"""The newest full release of a major version, as (version, commit). A test release does not count."""
	found = {}
	for name, commit in refs.items():
		if (match := RELEASE.search(name)) and int(match[1]) == major:
			number = tuple(int(part) for part in match.groups()[:3])
			if match[4] or number not in found:  # ^{} is the commit an annotated tag stands for
				found[number] = commit
	if not found:
		return None
	number = max(found)
	return ".".join(map(str, number)), found[number]


def look(pin, ask=remote):
	"""One row: (app, pinned, newest, commit to pin, link), or None when the pin is the newest."""
	app, version, commit, repository, *branch = pin
	major = int(version.split(".")[0])
	if major == 0:  # no releases upstream: the pin is a commit, so compare with the end of its branch
		wanted = f"refs/heads/{branch[0]}" if branch else "HEAD"
		end = ask(repository, wanted).get(wanted)
		if not end:
			raise LookupError(f"{app}: {wanted} not found in {repository}")
		if end == commit:
			return None
		where = branch[0] if branch else "its main branch"
		return app, commit[:8], f"{end[:8]} on {where} (no releases)", end, f"https://github.com/{repository}/compare/{commit}...{end}"
	found = newest(ask(repository, f"refs/tags/v{major}.*"), major)
	if not found:
		raise LookupError(f"{app}: no release of version {major} found in {repository}")
	if tuple(map(int, found[0].split("."))) <= tuple(map(int, version.split("."))):
		return None
	return app, version, found[0], found[1], f"https://github.com/{repository}/compare/v{version}...v{found[0]}"


def written(rows, looked_at):
	lines = [
		"Made by `scripts/framework_updates.py`, once a month. It changes nothing: what to do with it is in "
		"[MONTHLY_UPDATE.md](https://github.com/WB-DevWorld/CETECH-ERPNext/blob/main/docs/runbooks/MONTHLY_UPDATE.md).",
		"",
	]
	if not rows:
		return "\n".join([*lines, f"All {looked_at} pinned apps are at their newest version. This issue can be closed.", ""])
	lines += [
		f"{len(rows)} of {looked_at} pinned apps have something newer:",
		"",
		"| App | Pinned | Newest | Commit to pin | What changed |",
		"|---|---|---|---|---|",
	]
	lines += [f"| {app} | {old} | {new} | `{commit}` | [compare]({link}) |" for app, old, new, commit, link in rows]
	lines += [
		"",
		"CRM, Learning and Insights must be releases made for the Frappe that is pinned (`base/full/APPS` says why).",
		"",
	]
	return "\n".join(lines)


def gh(*args):
	return subprocess.run(["gh", *args], capture_output=True, text=True, check=True, cwd=ROOT).stdout


def write_issue(body, behind, run=gh):
	"""One open issue, ours by its title and its author. Somebody else's with the same title is left alone."""
	rows = json.loads(run("issue", "list", "--state", "open", "--limit", "500", "--json", "number,title,author"))
	ours = [row["number"] for row in rows if row["title"] == TITLE and row["author"]["login"] in ("app/github-actions", "github-actions")]
	if not ours and not behind:
		return "nothing newer, and no issue is open"
	with tempfile.NamedTemporaryFile("w", suffix=".md", encoding="utf-8") as f:
		f.write(body)
		f.flush()
		if ours:
			run("issue", "edit", str(min(ours)), "--body-file", f.name)
			return f"brought up to date: issue {min(ours)}"
		return "opened: " + run("issue", "create", "--title", TITLE, "--body-file", f.name).strip()


def main():
	parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
	parser.add_argument("--issue", action="store_true")
	args = parser.parse_args()
	pinned = pins()
	# An app that cannot be looked at stops everything: a list with a hole would read as "up to date".
	rows = [row for row in map(look, pinned) if row]
	body = written(rows, len(pinned))
	print(body)
	if args.issue:
		print(write_issue(body, bool(rows)))


if __name__ == "__main__":
	sys.exit(main())
