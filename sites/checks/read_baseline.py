"""What a site is running, one fact a line, to compare before and after a deploy. Reads only.

    ../env/bin/python read_baseline.py <site> > before.txt
    (the deploy and its migrate)
    ../env/bin/python read_baseline.py <site> > after.txt
    diff before.txt after.txt

Run from the bench `sites` folder, in the backend container of the application. It says:

    time     when it was read, in UTC
    app      each installed app with its version, and its commit where the app's folder has its history
             (the suite image copies the apps in without it: the tag is in the release manifest then)
    switch   every tick box of the two apps' settings pages, of each store connection and each market,
             and of the lines in their tables, as 0 or 1. Nothing else of those records is read, so no
             address and no key can be printed
    role     each role that somebody who works at the desk holds: how many people, and the role's
             Home Page. No person is named
    people   how many have a Default Workspace or a Default App of their own
    workers  the workers that answer and the queues each takes; how many jobs wait in each queue;
             whether the timed jobs run
    browser  the three things a browser compares before it uses the copy of a page that it kept: the
             build number, the number that a migrate or a cleared cache changes, and the date of the
             page. With all three the same, a browser that has opened the page before does not ask the
             server for it again

The first line of the output names the site. Keep the two files with the project's private notes, not
in a repository or an issue: a store connection's name can be a shop's.
"""

import datetime
import os
import subprocess
import sys

import frappe

OURS = ("cetech_pim", "cetech_commerce_bridge")
# Record types that are not settings pages and carry switches all the same (scripts/make_reference.py).
WITH_SWITCHES = ("Bridge Store Connection", "Bridge Market")
PAGES = ("pim-home", "store-home")


def say(kind, text):
	print(f"{kind}: {text}", flush=True)


def commit_of(app):
	"""The short commit of an app's folder, or why there is none."""
	folder = os.path.join("..", "apps", app)
	done = subprocess.run(["git", "-C", folder, "rev-parse", "--short", "HEAD"], capture_output=True, text=True)
	return done.stdout.strip() if done.returncode == 0 and done.stdout.strip() else "copied in without its history"


def apps():
	for app in frappe.get_installed_apps():
		try:
			version = frappe.get_attr(f"{app}.__version__")
		except Exception:  # noqa: BLE001 - an app without a version is still an app
			version = "no version"
		say("app", f"{app} {version} ({commit_of(app)})")


def boxes(meta):
	return [f for f in meta.fields if f.fieldtype == "Check"]


def tables(meta):
	return [f for f in meta.fields if f.fieldtype == "Table"]


def switches_of(doc, where):
	"""The tick boxes of one record and of the lines in its tables."""
	for field in boxes(doc.meta):
		say("switch", f"{where} / {field.label or field.fieldname} [{field.fieldname}]: {int(doc.get(field.fieldname) or 0)}")
	for table in tables(doc.meta):
		inner = boxes(frappe.get_meta(table.options))
		for row in doc.get(table.fieldname) or []:
			for field in inner:
				line = f"{table.label or table.fieldname}, line {row.idx}"
				say("switch", f"{where} / {line} / {field.label or field.fieldname} [{field.fieldname}]: {int(row.get(field.fieldname) or 0)}")


def switches():
	modules = frappe.get_all("Module Def", filters={"app_name": ["in", OURS]}, pluck="name")
	pages = frappe.get_all("DocType", filters={"module": ["in", modules], "issingle": 1}, pluck="name", order_by="name")
	for name in pages:
		switches_of(frappe.get_doc(name), name)
	for kind in WITH_SWITCHES:
		if not frappe.db.exists("DocType", kind):
			continue
		for name in frappe.get_all(kind, pluck="name", order_by="name"):
			switches_of(frappe.get_doc(kind, name), f"{kind} {name}")


def roles():
	people = frappe.get_all("User", filters={"enabled": 1, "user_type": "System User", "name": ["not in", ["Administrator", "Guest"]]}, fields=["name", "default_workspace", "default_app"])
	names = [person.name for person in people]
	held = {}
	if names:
		for row in frappe.get_all("Has Role", filters={"parenttype": "User", "parent": ["in", names]}, fields=["role"]):
			held[row.role] = held.get(row.role, 0) + 1
	homes = dict(frappe.get_all("Role", fields=["name", "home_page"], as_list=True))
	for role in sorted(held):
		say("role", f"{role}: {held[role]} {'person' if held[role] == 1 else 'people'}; Home Page {homes.get(role) or 'none'}")
	say("people", f"{len(people)} work at the desk; {sum(1 for p in people if p.default_workspace)} have a Default Workspace; {sum(1 for p in people if p.default_app)} have a Default App")
	say("people", f"Portal Settings' Default Portal Home: {frappe.db.get_single_value('Portal Settings', 'default_portal_home') or 'none'}")


def workers():
	from frappe.utils.background_jobs import get_queues, get_workers
	from frappe.utils.scheduler import is_scheduler_inactive

	try:
		found = sorted(", ".join(sorted(name.rsplit(":", 1)[-1] for name in worker.queue_names())) for worker in get_workers())
		for queues in found:
			say("workers", f"a worker for {queues}")
		say("workers", f"{len(found)} answer")
		for queue in sorted(get_queues(), key=lambda q: q.name):
			say("workers", f"queue {queue.name.rsplit(':', 1)[-1]}: {queue.count} jobs wait")
	except Exception as exc:  # noqa: BLE001 - a queue that cannot be reached is itself the finding
		say("workers", f"the queue could not be asked ({type(exc).__name__})")
	say("workers", f"timed jobs: {'do not run' if is_scheduler_inactive(verbose=False) else 'run'}")
	last = frappe.db.get_value("Scheduled Job Log", {}, "creation", order_by="creation desc")
	say("workers", f"last timed job recorded: {last.strftime('%Y-%m-%d %H:%M') if last else 'none'}")


def browser():
	from frappe.utils import get_build_version

	say("browser", f"build number: {get_build_version()}")
	say("browser", f"number changed by a migrate or a cleared cache: {frappe.client_cache.get_value('metadata_version') or 'not set yet'}")
	for page in PAGES:
		say("browser", f"page {page}: {frappe.db.get_value('Page', page, 'modified') or 'not on this site'}")


def main():
	if len(sys.argv) != 2:
		sys.exit(__doc__)
	frappe.init(site=sys.argv[1])
	frappe.connect()
	frappe.set_user("Administrator")
	try:
		print(f"site {sys.argv[1]}", flush=True)
		say("time", datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M UTC"))
		apps()
		switches()
		roles()
		workers()
		browser()
	finally:
		frappe.db.rollback()
		frappe.destroy()


if __name__ == "__main__":
	main()
