#!/usr/bin/env python3
"""Write docs/reference/ from the code of the two apps, so that the lists of record types,
web methods, hooks and scheduled jobs are never typed by hand.

    python3 scripts/make_reference.py --pim ../cetech_pim --bridge ../cetech_commerce_bridge
    python3 scripts/make_reference.py --pim ... --bridge ... --check

Both folders are clones of the apps' repositories at the commit to describe. --check writes
nothing and fails when a page is out of date. It reads the files only: no app code is run.
Needs Python 3.14, the version the apps are written for (`uv python install 3.14`).
"""

import argparse
import ast
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "reference"
APPS = {"pim": ("cetech_pim", "PIM"), "bridge": ("cetech_commerce_bridge", "Commerce Bridge")}
STANDARD = {"Section Break", "Column Break", "Tab Break", "HTML", "Button", "Heading", "Fold"}


def cell(text):
	return " ".join(str(text or "").split()).replace("|", "\\|")


def first_sentence(text):
	text = cell(text)
	return text.split(". ")[0].rstrip(".") if text else ""


def commit(folder):
	return subprocess.run(
		["git", "-C", str(folder), "rev-parse", "--short=8", "HEAD"], capture_output=True, text=True, check=True
	).stdout.strip()


def version(folder, app):
	for line in (folder / app / "__init__.py").read_text(encoding="utf-8").splitlines():
		if line.startswith("__version__"):
			return line.split("=")[1].strip().strip("\"'")
	return "?"


def python_files(folder, app):
	for path in sorted((folder / app).rglob("*.py")):
		parts = path.relative_to(folder / app).parts
		if "tests" not in parts and not path.name.startswith("test_"):
			yield path


def record_types(folder, app):
	for path in sorted((folder / app).rglob("doctype/*/*.json")):
		if path.stem == path.parent.name:
			data = json.loads(path.read_text(encoding="utf-8"))
			if data.get("doctype") == "DocType":
				yield data


def data_model(apps):
	page = [
		"# Data model: every record type of the two apps",
		"",
		"What each record holds is in its own words, from the app's code. Records of ERPNext itself are not listed; which of them the apps read or change is in [ARCHITECTURE.md](../ARCHITECTURE.md), sections 4 and 7. How the records follow each other from product to order is in [DATA_FLOWS.md](../engineering/DATA_FLOWS.md).",
		"",
		"**Kind:** *settings* is one record for the site, *row* lives inside another record, *submitted* is final once submitted, *record* is everything else. **Boxes** counts the fields that hold a value. **Links to** names the other record types it points at. **Changed by** names the roles that may write it, besides rows, which follow the record they are in.",
	]
	for folder, app, title in apps:
		types = sorted(record_types(folder, app), key=lambda d: d["name"].lower())
		page += ["", f"## {title}: {len(types)} record types"]
		for module in sorted({d["module"] for d in types}):
			page += ["", f"### Module {module}", "", "| Record type | Kind | Boxes | What it is | Links to | Changed by |", "|---|---|---|---|---|---|"]
			for d in (d for d in types if d["module"] == module):
				kind = "settings" if d.get("issingle") else "row" if d.get("istable") else "submitted" if d.get("is_submittable") else "record"
				fields = [f for f in d["fields"] if f["fieldtype"] not in STANDARD]
				links = sorted({f["options"] for f in fields if f["fieldtype"] in ("Link", "Table", "Table MultiSelect") and f.get("options")} - {d["name"]})
				roles = sorted({p["role"] for p in d.get("permissions", []) if p.get("write") and not p.get("permlevel")})
				what = cell(d.get("description")) or "(no description in the code)"
				page.append(f"| {d['name']} | {kind} | {len(fields)} | {what} | {', '.join(links)} | {', '.join(roles)} |")
	return page


def web_methods(folder, app):
	for path in python_files(folder, app):
		for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
			if not isinstance(node, ast.FunctionDef):
				continue
			for mark in node.decorator_list:
				call = mark.func if isinstance(mark, ast.Call) else mark
				if not (isinstance(call, ast.Attribute) and call.attr == "whitelist"):
					continue
				options = {k.arg: ast.literal_eval(k.value) for k in getattr(mark, "keywords", []) if isinstance(k.value, (ast.Constant, ast.List))}
				yield {
					"path": ".".join(path.relative_to(folder).with_suffix("").parts) + "." + node.name,
					"takes": ", ".join(a.arg for a in node.args.args + node.args.kwonlyargs if a.arg != "self"),
					"how": ", ".join(options.get("methods") or ["any"]),
					"guest": bool(options.get("allow_guest")),
					"what": first_sentence(ast.get_docstring(node)),
				}


def interfaces(apps):
	page = [
		"# Interfaces: what can be called",
		"",
		"Three kinds of door, from the code. **They are not a public API for outside systems.** The web methods serve the apps' own screens, over Frappe's `/api/method/<path>`, and each checks the rights of the signed-in person. Outside systems meet the Bridge through the agreements listed in [contracts](../contracts/README.md) and [CONNECTIONS.md](../CONNECTIONS.md).",
	]
	folder, app, _ = apps[0]
	tree = ast.parse((folder / app / "api.py").read_text(encoding="utf-8"))
	origin = {}
	names = []
	for node in tree.body:
		if isinstance(node, ast.ImportFrom):
			for alias in node.names:
				origin[alias.asname or alias.name] = (node.module, alias.name)
		if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", "") == "__all__":
			names = ast.literal_eval(node.value)
	page += ["", f"## The PIM's public surface: {len(names)} names in `cetech_pim.api`", "", "The only part of the PIM another app may import (ADR-0005).", "", "| Name | Lives in | Takes | What it does |", "|---|---|---|---|"]
	for name in names:
		module, real = origin.get(name, ("", name))
		takes = what = ""
		source = folder / Path(*module.split(".")).with_suffix(".py")
		if not source.exists():
			source = folder / Path(*module.split(".")) / "__init__.py"
		if source.exists():
			for node in ast.parse(source.read_text(encoding="utf-8")).body:
				if isinstance(node, (ast.FunctionDef, ast.ClassDef)) and node.name == real:
					what = first_sentence(ast.get_docstring(node))
					if isinstance(node, ast.FunctionDef):
						takes = ", ".join(a.arg for a in node.args.args + node.args.kwonlyargs)
		page.append(f"| `{name}` | `{module}` | {takes} | {what} |")
	for folder, app, title in apps:
		methods = sorted(web_methods(folder, app), key=lambda m: m["path"])
		page += ["", f"## {title}: {len(methods)} web methods", "", "| Method | Takes | HTTP | Without signing in | What it does |", "|---|---|---|---|---|"]
		page += [f"| `{m['path']}` | {m['takes']} | {m['how']} | {'**yes**' if m['guest'] else 'no'} | {m['what']} |" for m in methods]
	return page


def hook_values(folder, app):
	"""The hooks as written, with `**{... for ...}` and other worked-out parts evaluated on their own."""
	tree = ast.parse((folder / app / "hooks.py").read_text(encoding="utf-8"))
	wanted = {"scheduler_events", "doc_events", "override_whitelisted_methods", "permission_query_conditions", "has_permission", "on_login", "page_renderer"}
	names = {}
	for node in tree.body:
		if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", "") in wanted:
			literal = ast.Expression(node.value)
			for part in ast.walk(literal):
				if isinstance(part, (ast.Call, ast.Attribute, ast.Import)):
					raise SystemExit(f"{app}/hooks.py: {node.targets[0].id} is more than plain values; teach this script")
			names[node.targets[0].id] = eval(compile(ast.fix_missing_locations(literal), "hooks", "eval"), {"__builtins__": {}})
	return names


def listed(value):
	return value if isinstance(value, list) else [value]


def hooks(apps):
	page = [
		"# Hooks and scheduled jobs",
		"",
		"Every place where the two apps take part in what Frappe and ERPNext do, from each app's `hooks.py`. Upstream code is never changed; this is the full list of how its behaviour differs here. A job that runs is not a job that acts: most first ask whether a person has switched the work on.",
	]
	for folder, app, title in apps:
		found = hook_values(folder, app)
		page += ["", f"## {title}: scheduled jobs", "", "| When | Job |", "|---|---|"]
		for when, jobs in found.get("scheduler_events", {}).items():
			if when == "cron":
				for clock, names in jobs.items():
					page += [f"| cron `{clock}` | `{name}` |" for name in names]
			else:
				page += [f"| {'every few minutes (`all`)' if when == 'all' else when} | `{name}` |" for name in jobs]
		page += ["", f"## {title}: what happens when an ERPNext or app record changes", "", "| Record type | Event | Runs |", "|---|---|---|"]
		for record, events in found.get("doc_events", {}).items():
			for event, names in events.items():
				page += [f"| {record} | {event} | `{name}` |" for name in listed(names)]
		page += ["", f"## {title}: routes and rights changed", "", "| Kind | On | Becomes |", "|---|---|---|"]
		for kind in ("override_whitelisted_methods", "permission_query_conditions", "has_permission"):
			page += [f"| {kind} | {key} | `{value}` |" for key, value in found.get(kind, {}).items()]
		for kind in ("on_login", "page_renderer"):
			page += [f"| {kind} | every {'sign-in' if kind == 'on_login' else 'page'} | `{value}` |" for value in listed(found.get(kind, []))]
	return page


def switches(apps):
	page = [
		"# Switches and settings",
		"",
		"Every tick box on the apps' settings pages and on a store's connection, from the code, with the value it starts at. **Whether a switch is on at a site is not written here**: look at the site. A switch that reaches a shop, a customer or money is turned on by the owner only (ARCHITECTURE.md, section 12.3).",
	]
	for folder, app, title in apps:
		for d in sorted(record_types(folder, app), key=lambda d: d["name"].lower()):
			boxes = [f for f in d["fields"] if f["fieldtype"] == "Check" and not f.get("read_only") and not f.get("hidden")]
			if boxes and (d.get("issingle") or d["name"] in ("Bridge Store Connection", "Bridge Market")):
				page += ["", f"## {d['name']} ({title})", "", "| Switch | Starts | What it says on the page |", "|---|---|---|"]
				page += [f"| {cell(f.get('label') or f['fieldname'])} | {'on' if str(f.get('default') or '0') == '1' else 'off'} | {cell(f.get('description'))} |" for f in boxes]
	return page


def main():
	parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
	parser.add_argument("--pim", type=Path, required=True)
	parser.add_argument("--bridge", type=Path, required=True)
	parser.add_argument("--check", action="store_true")
	args = parser.parse_args()
	apps = [(getattr(args, key), *APPS[key]) for key in ("pim", "bridge")]
	stamp = "; ".join(f"`{app}` {version(folder, app)} at `{commit(folder)}`" for folder, app, _ in apps)
	note = f"<!-- Made by scripts/make_reference.py. Do not edit by hand. -->\n\nRead from the code of {stamp}. This is what `main` holds, which can be newer than what a site runs."
	stale = []
	for name, make in {"DATA_MODEL.md": data_model, "INTERFACES.md": interfaces, "HOOKS_AND_JOBS.md": hooks, "SWITCHES.md": switches}.items():
		page = make(apps)
		body = "\n".join([page[0], "", "%s", *page[1:]]) + "\n"
		target = OUT / name
		if args.check:
			# The commit may move without changing a list, so the note is left out of the comparison.
			old = target.read_text(encoding="utf-8") if target.exists() else ""
			head, tail = body.split("%s")
			if not (old.startswith(head) and old.endswith(tail)):
				stale.append(name)
		else:
			OUT.mkdir(parents=True, exist_ok=True)
			target.write_text(body.replace("%s", note, 1), encoding="utf-8")
	if stale:
		print("Out of date, run scripts/make_reference.py: " + ", ".join(stale), file=sys.stderr)
		return 1
	print("Reference pages are " + ("up to date." if args.check else "written."))
	return 0


if __name__ == "__main__":
	sys.exit(main())
