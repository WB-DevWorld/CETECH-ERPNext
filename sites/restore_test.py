"""Prove that a copy of the site can be brought back: restore it into a new, empty site, compare, time it.

Run inside a bench container, from the bench's `sites` folder. `restore_test.sh` beside this file does that
on a throwaway bench without a way out. How, when and who: docs/runbooks/RESTORE_TEST.md.

	../env/bin/python restore_test.py record <site> [folder]   on the real site, after the nightly copy: writes
	                                                           <stamp>-<site>-record.json beside the copy, with
	                                                           each file's sha256 and the number of records.
	                                                           Reads the site; changes nothing in it.
	../env/bin/python restore_test.py fetch <folder>           the newest set from the bucket into <folder>
	../env/bin/python restore_test.py run <folder> [--keep]    restore the newest set in <folder> into a new site
	../env/bin/python restore_test.py run bucket [--keep]      the two in one

Options for fetch and run:  --stamp 20270101_020000 (another set than the newest), --out <folder> (results).
--keep leaves the restored site and the fetched files. Both hold customers' details: remove them the same day.

Settings by environment. None is printed or written down:
	DB_ROOT_PASSWORD                     the scratch database server's own root password (run)
	DB_ROOT_USER                         root
	RESTORE_DB_PREFIX                    restoretest: how the new database's name begins
	RESTORE_S3_BUCKET, RESTORE_S3_KEY_ID, RESTORE_S3_SECRET      a key that can only read
	RESTORE_S3_ENDPOINT, RESTORE_S3_REGION, RESTORE_S3_PREFIX    when the store needs them

What keeps the copy from reaching out, all of it before the first record is loaded or before anything could
run: the new site's config pauses the scheduler, mutes email, shows the maintenance page and names a queue
that does not exist, so that no job can be handed to a worker. Straight after the load every store is set to
Disabled, everything in `site_steps.py mute` is switched off, and every stored key is wiped from the copy.

The new site always has a new name and a new database. A site that exists is refused.

Ends with 0 (PASSED), 3 (RESTORED, NOT FULLY PROVED: something could not be compared) or 1 (FAILED).
"""

import argparse
import gzip
import hashlib
import json
import os
import re
import secrets
import shutil
import subprocess
import sys
import tarfile
import time
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
NO_QUEUE = "redis://127.0.0.1:1"
STAMP = re.compile(r"(\d{8}_\d{6})-")
PARTS = {
	"database": "-database.sql.gz",
	"private files": "-private-files.tar",
	"public files": "-files.tar",
	"site config": "-site_config_backup.json",
	"record": "-record.json",
}
OLD_AFTER_HOURS = 36

# Counted by `record` and again after the restore, up to the moment of the copy.
COUNTED = (
	"Company",
	"User",
	"Item",
	"Item Price",
	"Supplier",
	"Customer",
	"Address",
	"Warehouse",
	"Bin",
	"File",
	"Quotation",
	"Sales Order",
	"Delivery Note",
	"Sales Invoice",
	"Purchase Order",
	"Purchase Receipt",
	"Purchase Invoice",
	"Payment Entry",
	"Journal Entry",
	"GL Entry",
	"Stock Entry",
	"Stock Ledger Entry",
	"Employee",
	"PIM Product Model",
	"PIM SKU",
	"PIM Sellable Offer",
	"PIM Listing",
	"PIM Localized Content",
	"PIM Product Media",
	"PIM Publication Snapshot",
	"PIM External Entity Mapping",
	"Bridge Store Connection",
	"Bridge Store Product",
	"Bridge Store Order",
	"Bridge Outgoing Change",
)


class Refused(Exception):
	"""A fault in plain words, which ends the test."""


def say(*parts):
	print(" ".join(str(part) for part in parts), flush=True)


# ---------------------------------------------------------------- the set of files


def part_of(name):
	name = name.replace(".tgz", ".tar")
	for part, ending in PARTS.items():  # "private files" stands before "public files": both end in -files.tar
		if name.endswith(ending):
			return part
	return None


def find_set(folder, stamp=None):
	"""The newest set in a folder, as {part: path}, with its stamp."""
	sets = {}
	for path in Path(folder).iterdir():
		found = STAMP.match(path.name)
		if found and path.is_file() and part_of(path.name):
			sets.setdefault(found[1], {})[part_of(path.name)] = path
		elif found and re.search(r"-enc\.(sql\.gz|tar|tgz)$", path.name):
			raise Refused(f"{path.name} is encrypted. Decrypt the set first; this test reads plain files.")
	stamps = [each for each in sets if "database" in sets[each] and each == (stamp or each)]
	if not stamps:
		raise Refused(f"no set with a database{f' of {stamp}' if stamp else ''} in {folder}")
	return max(stamps), sets[max(stamps)]


def sha256(path):
	with open(path, "rb") as f:
		return hashlib.file_digest(f, "sha256").hexdigest()


def reads_to_the_end(path):
	"""The database file unpacks completely and carries the last line a complete dump has."""
	tail = b""
	try:
		with gzip.open(path) as f:
			while block := f.read(1 << 20):
				tail = (tail + block)[-400:]
	except (OSError, EOFError) as fault:
		raise Refused(f"the database file does not unpack to its end: {fault}") from None
	if b"-- Dump completed" not in tail:
		raise Refused("the database file ends too early: its last line is missing")


def members(path):
	"""The files of an archive as {path in the site: sha256}. Refuses a name that leaves its folder."""
	private = part_of(path.name) == "private files"
	start = ("private" if private else "public", "files")
	found = {}
	try:
		with tarfile.open(path) as archive:
			for member in archive:
				# As tar --strip 2 counts them: "./<site>/public/files/a.jpg"
				parts = tuple(member.name.split("/"))[2:]
				if (
					".." in parts
					or parts[:2] != start[: len(parts)]
					or not (member.isfile() or member.isdir())
				):
					raise Refused(f"{path.name} holds something that does not belong there: {member.name}")
				if member.isfile():
					found["/".join(parts)] = hashlib.file_digest(
						archive.extractfile(member), "sha256"
					).hexdigest()
	except (tarfile.TarError, EOFError) as fault:
		raise Refused(f"{path.name} does not read to its end: {fault}") from None
	return found


def check_set(files, unproved):
	"""Checksums where the set has them, and always: does each file read to its end?"""
	record = {}
	if "record" in files:
		record = json.loads(files["record"].read_text())
		for part, path in files.items():
			if part == "record":
				continue
			expected = record["sha256"].get(path.name)
			if not expected:
				raise Refused(f"{path.name} is not in the record of this copy")
			if sha256(path) != expected:
				raise Refused(f"{path.name} is not the file that was recorded: its checksum differs")
		missing = set(record["sha256"]) - {path.name for path in files.values()}
		if missing:
			raise Refused(f"missing from the set: {', '.join(sorted(missing))}")
	else:
		unproved.append("no record came with the copy, so its checksums and counts could not be compared")
	for part in ("public files", "private files", "site config"):
		if part not in files:
			unproved.append(f"the set has no {part}")
	reads_to_the_end(files["database"])
	archives = {}
	for part in ("public files", "private files"):
		if part in files:
			archives.update(members(files[part]))
	return record, archives


# ---------------------------------------------------------------- the bucket


def bucket_client():
	import boto3

	missing = [
		name
		for name in ("RESTORE_S3_BUCKET", "RESTORE_S3_KEY_ID", "RESTORE_S3_SECRET")
		if not os.environ.get(name)
	]
	if missing:
		raise Refused(f"not set: {', '.join(missing)}")
	return boto3.client(
		"s3",
		endpoint_url=os.environ.get("RESTORE_S3_ENDPOINT") or None,
		region_name=os.environ.get("RESTORE_S3_REGION") or None,
		aws_access_key_id=os.environ["RESTORE_S3_KEY_ID"],
		aws_secret_access_key=os.environ["RESTORE_S3_SECRET"],
	)


def fetch(folder, stamp=None):
	"""The newest set of the bucket into folder. Only lists and reads. Returns the bytes fetched."""
	client, bucket = bucket_client(), os.environ["RESTORE_S3_BUCKET"]
	sets = {}
	try:
		pages = client.get_paginator("list_objects_v2").paginate(
			Bucket=bucket, Prefix=os.environ.get("RESTORE_S3_PREFIX", "")
		)
		for page in pages:
			for each in page.get("Contents", []):
				name = each["Key"].rsplit("/", 1)[-1]
				found = STAMP.match(name)
				if found and (part_of(name) or "-enc." in name):
					sets.setdefault(found[1], []).append((each["Key"], name, each["Size"]))
		wanted = stamp or max(sets, default=None)
		if wanted not in sets:
			raise Refused("the bucket holds no copy" + (f" of {stamp}" if stamp else ""))
		Path(folder).mkdir(parents=True, exist_ok=True, mode=0o700)
		for key, name, size in sets[wanted]:
			goal = Path(folder) / name
			client.download_file(bucket, key, str(goal))
			if goal.stat().st_size != size:
				raise Refused(f"{name} came down with another size than the bucket lists")
	except Refused:
		raise
	except Exception as fault:  # the store's own words can name the bucket and its address: keep to the kind
		code = getattr(fault, "response", {}).get("Error", {}).get("Code", "")
		raise Refused(f"the bucket could not be read: {type(fault).__name__} {code}".strip()) from None
	return sum(size for _key, _name, size in sets[wanted])


# ---------------------------------------------------------------- the site


def bench(*args, secret=()):
	"""One bench command in its own process. Arguments go in by standard input, so that no password can be
	read in the list of running programs."""
	code = (
		"import json, sys; sys.argv = ['bench', 'frappe', *json.loads(sys.stdin.readline())];"
		"from frappe.utils import bench_helper; bench_helper.main()"
	)
	done = subprocess.run(
		[sys.executable, "-c", code],
		input=json.dumps([*args, *secret]) + "\n",
		capture_output=True,
		text=True,
	)
	if done.returncode:
		words = (done.stdout + done.stderr).replace("\r", "\n")
		for hidden in secret[1::2]:
			words = words.replace(hidden, "***")
		raise Refused(f"bench {' '.join(args[:3])} failed:\n" + "\n".join(words.strip().splitlines()[-12:]))
	return done.stdout


def root_login():
	password = os.environ.get("DB_ROOT_PASSWORD")
	if not password:
		raise Refused("not set: DB_ROOT_PASSWORD")
	return ("--db-root-username", os.environ.get("DB_ROOT_USER", "root"), "--db-root-password", password)


def new_site(site):
	if os.path.lexists(site):
		raise Refused(f"the site {site} exists. This test only ever makes a new one.")
	login = root_login()
	# A fresh random name. Naming one ourselves is how a database that exists could be touched.
	database = f"{os.environ.get('RESTORE_DB_PREFIX', 'restoretest')}_{secrets.token_hex(6)}"
	try:
		bench(
			"new-site",
			site,
			"--db-name",
			database,
			"--mariadb-user-host-login-scope=%",
			secret=(*login, "--admin-password", secrets.token_hex(16)),
		)
	except Refused:
		shutil.rmtree(site, ignore_errors=True)  # bench takes its half-made database away itself
		raise


def close_the_doors(site):
	"""In the config, so that it holds for whatever database is loaded into the site."""
	path = Path(site) / "site_config.json"
	config = json.loads(path.read_text())
	config.update(pause_scheduler=1, mute_emails=1, maintenance_mode=1, redis_queue=NO_QUEUE)
	path.write_text(json.dumps(config, indent=1))


def restore(site, files):
	args = ["--site", site, "restore", str(files["database"])]
	if "public files" in files:
		args += ["--with-public-files", str(files["public files"])]
	if "private files" in files:
		args += ["--with-private-files", str(files["private files"])]
	bench(*args, secret=root_login())


def remove(site, out):
	graveyard = Path(out) / f"removed-{secrets.token_hex(4)}"
	bench(
		"drop-site",
		site,
		"--no-backup",
		"--force",
		"--archived-sites-path",
		str(graveyard),
		secret=root_login(),
	)
	shutil.rmtree(graveyard)


def connect(site):
	import frappe

	frappe.init(site, sites_path=".")
	frappe.connect()
	return frappe


def when(stamp):
	return datetime.strptime(stamp, "%Y%m%d_%H%M%S")


def counts(frappe, stamp):
	"""Records made up to the moment of the copy: what was made while or after it was taken must not matter."""
	return {
		doctype: frappe.db.sql(f"select count(*) from `tab{doctype}` where creation <= %s", (when(stamp),))[
			0
		][0]
		for doctype in COUNTED
		if frappe.db.table_exists(doctype)
	}


def key_opens(frappe, files, unproved):
	"""Does the copy's own encryption key open the keys stored in it? Nothing opened is shown or kept."""
	from cryptography.fernet import Fernet, InvalidToken

	rows = frappe.db.sql("select password from `__Auth` where encrypted = 1")
	key = (
		json.loads(files["site config"].read_text()).get("encryption_key") if "site config" in files else None
	)
	if not key or not rows:
		unproved.append(
			"the site config has no encryption key"
			if rows
			else "the copy holds no stored key to try the encryption key on"
		)
		return 0
	box, shut = Fernet(key.encode()), 0
	for (value,) in rows:
		try:
			box.decrypt(value.encode())
		except InvalidToken:
			shut += 1
	if shut:
		raise Refused(f"the encryption key of the copy does not open {shut} of its {len(rows)} stored keys")
	return len(rows)


def switch_off(frappe):
	sys.path.insert(0, str(HERE / "rebuild"))
	import site_steps

	site_steps.mute()
	frappe.db.sql("delete from `__Auth` where encrypted = 1")
	frappe.db.commit()
	say("stored keys wiped from the copy: it cannot sign in at any shop, mail server or other service")


def still_open(frappe, site):
	"""What could still reach out, in words. Nothing, when all went well."""
	config = json.loads((Path(site) / "site_config.json").read_text())
	found = [key for key in ("pause_scheduler", "mute_emails", "maintenance_mode") if not config.get(key)]
	if config.get("redis_queue") != NO_QUEUE:
		found.append("redis_queue")
	if frappe.utils.cint(frappe.db.get_single_value("System Settings", "enable_scheduler")):
		found.append("the scheduler")
	if frappe.db.sql("select 1 from `__Auth` where encrypted = 1 limit 1"):
		found.append("stored keys")
	if frappe.db.table_exists("PIM External Instance"):
		live = frappe.db.count("PIM External Instance", {"outbound_mode": ["!=", "Disabled"]})
		found += [f"{live} stores that are not Disabled"] if live else []
	return found


def compare_files(site, archives):
	wrong = [
		name
		for name, digest in archives.items()
		if not (Path(site) / name).is_file() or sha256(Path(site) / name) != digest
	]
	if wrong:
		raise Refused(f"{len(wrong)} of {len(archives)} files did not come back as they are in the archive")


def files_without_a_file(frappe, site):
	"""File records whose file is not in the copy. Real sites have a few, so this is told and not judged."""
	rows = frappe.db.sql(
		"select distinct file_url from `tabFile` where is_folder = 0 and (file_url like '/files/%%' or file_url like '/private/files/%%')"
	)
	return sum(
		not (Path(site) / (url if url.startswith("/private") else f"/public{url}").lstrip("/")).is_file()
		for (url,) in rows
	)


def broken_tables(frappe):
	bad = []
	for doctype in COUNTED:
		if frappe.db.table_exists(doctype):
			answer = frappe.db.sql(f"check table `tab{doctype}` quick", as_dict=True)
			if answer[-1].Msg_text.lower() != "ok":
				bad.append(doctype)
	return bad


# ---------------------------------------------------------------- the steps


def record(site, folder=None):
	"""Beside the newest copy of a real site: the checksum of each file and the counts."""
	folder = Path(folder) if folder else Path(site) / "private" / "backups"
	stamp, files = find_set(folder)
	files.pop("record", None)
	frappe = connect(site)
	try:
		content = {
			"stamp": stamp,
			"sha256": {path.name: sha256(path) for path in files.values()},
			"counts": counts(frappe, stamp),
			"apps": {app: frappe.get_attr(f"{app}.__version__") for app in frappe.get_installed_apps()},
		}
	finally:
		frappe.destroy()
	goal = folder / files["database"].name.replace(PARTS["database"], PARTS["record"])
	goal.write_text(json.dumps(content, indent=1, sort_keys=True))
	goal.chmod(0o600)
	say(
		"written:",
		goal.name,
		"for",
		len(files),
		"files. Upload it to the bucket, into the folder of the copy.",
	)


def run(source, stamp=None, out=None, keep=False):
	started = datetime.now()
	out = Path(out or "../restore-tests").resolve()
	out.mkdir(parents=True, exist_ok=True, mode=0o700)
	site = f"restore-test-{started:%Y%m%d-%H%M%S}.local"
	parts, unproved, notes = [], [], []
	made = False
	fetched = None
	result = {"started": started.isoformat(timespec="seconds"), "site": site}

	def timed(name, call):
		say("==", name)
		begin = time.monotonic()
		try:
			return call()
		finally:
			parts.append((name, round(time.monotonic() - begin, 1)))

	def compare(record_of_copy):
		frappe = connect(site)
		try:
			found = counts(frappe, stamp)
			expected = record_of_copy.get("counts")
			if expected is not None:
				different = [
					f"{name}: {expected.get(name)} recorded, {found.get(name)} restored"
					for name in sorted(set(expected) | set(found))
					if expected.get(name) != found.get(name)
				]
				if different:
					raise Refused("the counts differ:\n  " + "\n  ".join(different))
			result["counts"] = {"compared": expected is not None, "record types": len(found), "found": found}
			if bad := broken_tables(frappe):
				raise Refused(f"the database reports damage in: {', '.join(bad)}")
			if lost := files_without_a_file(frappe, site):
				notes.append(
					f"{lost} File records name a file that is not in the copy. Was it missing on the real site too?"
				)
			if doors := still_open(frappe, site):
				raise Refused(f"still open on the copy: {', '.join(doors)}")
		finally:
			frappe.destroy()

	def load():
		nonlocal made
		new_site(site)
		made = True
		close_the_doors(site)

	def off():
		frappe = connect(site)
		try:
			result["stored keys opened"] = key_opens(frappe, files, unproved)
			switch_off(frappe)
		finally:
			frappe.destroy()

	try:
		root_login()
		if source == "bucket":
			fetched = out / f"fetched-{started:%Y%m%d-%H%M%S}"
			result["bytes fetched"] = timed("fetch from the bucket", lambda: fetch(fetched, stamp))
			source = fetched
		stamp, files = find_set(source, stamp)
		files = {part: path.resolve() for part, path in files.items()}
		age = (started - when(stamp)).total_seconds() / 3600
		result.update(copy=stamp, **{"hours old": round(age, 1)})
		if age > OLD_AFTER_HOURS:
			notes.append(f"the copy is {age:.0f} hours old. Is the nightly copy still being made?")
		kept_record, archives = timed("check the files", lambda: check_set(files, unproved))
		timed("a new, empty site with its doors closed", load)
		timed("load the database and the files", lambda: restore(site, files))
		timed("try the encryption key, then switch everything off", off)
		timed("compare every file", lambda: compare_files(site, archives))
		timed("compare the counts", lambda: compare(kept_record))
		result["files compared"] = len(archives)
		result["result"] = "RESTORED, NOT FULLY PROVED" if unproved else "PASSED"
	except Refused as fault:
		result["result"], result["why"] = "FAILED", str(fault)
	finally:
		if made and not keep:
			try:
				timed("remove the restored site", lambda: remove(site, out))
			except Exception as fault:
				result["result"] = "FAILED"
				result["why"] = (
					f"{result.get('why', '')}\nThe restored site {site} could NOT be removed: {fault}".strip()
				)
		if fetched and not keep:
			shutil.rmtree(fetched, ignore_errors=True)
	result.update(seconds=dict(parts), notes=notes, **{"not proved": unproved})
	result["seconds in all"] = round(sum(seconds for _name, seconds in parts), 1)
	path = out / f"result-{started:%Y%m%d-%H%M%S}.json"
	path.write_text(json.dumps(result, indent=1, default=str))
	report(result, path, keep and made)
	return {"PASSED": 0, "RESTORED, NOT FULLY PROVED": 3}.get(result["result"], 1)


def report(result, path, kept):
	say("\n" + result["result"])
	if result.get("why"):
		say(result["why"])
	if result.get("copy"):
		say(f"copy of {result['copy']}, {result['hours old']} hours old when the test began")
	for name, seconds in result["seconds"].items():
		say(f"{seconds:9.1f} s  {name}")
	say(f"{result['seconds in all']:9.1f} s  in all")
	if result.get("counts"):
		say(
			f"{result['counts']['record types']} record types counted, {'the same as recorded' if result['counts']['compared'] else 'NOT compared'};",
			f"{result['files compared']} files compared; {result['stored keys opened']} stored keys opened",
		)
	for line in result["not proved"]:
		say("not proved:", line)
	for line in result["notes"]:
		say("look at:", line)
	if kept:
		say(f"KEPT: {result['site']} holds customers' details. Remove it today.")
	say("written:", path, "(it holds counts: private, never into a repository)")


def main():
	parser = argparse.ArgumentParser(
		description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
	)
	parser.add_argument("step", choices=("record", "fetch", "run"))
	parser.add_argument(
		"source", help="the site for record; a folder for fetch; a folder or 'bucket' for run"
	)
	parser.add_argument("folder", nargs="?", help="record only: where the copy lies, when not in the site")
	parser.add_argument("--stamp")
	parser.add_argument("--out")
	parser.add_argument("--keep", action="store_true")
	args = parser.parse_args()
	if not Path("apps.txt").exists():
		raise SystemExit("Run this from the bench's sites folder.")
	try:
		if args.step == "record":
			record(args.source, args.folder)
		elif args.step == "fetch":
			say("fetched", fetch(args.source, args.stamp), "bytes")
		else:
			sys.exit(run(args.source, args.stamp, args.out, args.keep))
	except Refused as fault:
		say("FAILED:", fault)
		sys.exit(1)


if __name__ == "__main__":
	main()
