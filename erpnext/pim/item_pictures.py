"""Give Items a picture from ERPNext's own files, where their picture stood on a server that is gone.

Frank, 26 Dec 2026: many Items show an empty picture because it was only a link to another server.
This script puts picture files that were fetched and matched beforehand into the site's own public
files, and points the Items at them. The pictures are then in the site's backup and depend on nobody.

It reads a CSV file (business data, never kept in this repository) with the columns `item_code` and
`file`, the name of a picture in the folder given. Several Items may name the same file: it is kept once.

What it never does: replace a picture that works. An Item is changed only while its picture is empty or
contains the text given with --instead-of (the address that is gone). It fetches nothing from anywhere,
and it saves no Item: only the picture's address is written, so nothing is sent to a shop because of it.

Run from the bench's `sites` folder, as plain Python (never with bench console), as the bench's own user,
after a backup:

        ../env/bin/python /path/to/item_pictures.py <site> list.csv <folder> --instead-of <text>
        ../env/bin/python /path/to/item_pictures.py <site> list.csv <folder> --instead-of <text> --apply --kept old.csv

--kept names a new file that is written with each Item's old and new picture. To go back:

        ../env/bin/python /path/to/item_pictures.py <site> --take-back old.csv [--apply]

Taking back gives an Item its old address only while it still has the picture this script gave it. The
files stay. Written 50 Items at a time; if one fails, that group of 50 is taken back and the run stops.
Exit codes: 0 finished; 1 refused or stopped; 2 finished, with lines listed for a person.
"""

import csv
import os
import sys

BATCH = 50
# The first bytes of the kinds of picture a browser and a till show, and the ending each is kept with.
KINDS = ((b"\xff\xd8\xff", ".jpg"), (b"\x89PNG\r\n\x1a\n", ".png"), (b"GIF8", ".gif"))
KEPT = ("item_code", "old", "new")


def say(text):
    print(text, flush=True)


def kind_of(content):
    """The ending that fits what the file really holds, or None: an error page saved as .jpg is no picture."""
    if content[:4] == b"RIFF" and content[8:12] == b"WEBP":
        return ".webp"
    return next((ending for start, ending in KINDS if content.startswith(start)), None)


def read_list(lines, columns=("item_code", "file")):
    """[{column: value}] from the CSV's lines. Every cell is needed, except an old picture that was empty."""
    reader = csv.DictReader(lines)
    if set(reader.fieldnames or []) != set(columns):
        raise ValueError(f"the list needs exactly the columns {', '.join(columns)}")
    rows, seen = [], set()
    for number, line in enumerate(reader, start=2):
        if None in line or None in line.values():
            raise ValueError(f"line {number} does not have as many cells as the first line")
        row = {key: line[key].strip() for key in columns}
        empty = [key for key in columns if not row[key] and key != "old"]
        if empty:
            raise ValueError(f"line {number} has no {empty[0]}")
        if row["item_code"] in seen:
            raise ValueError(f"line {number}: {row['item_code']} is in the list twice")
        seen.add(row["item_code"])
        rows.append(row)
    if not rows:
        raise ValueError("the list is empty")
    return rows


def picture_path(folder, name):
    """The file of a picture in the folder. A name that leads out of the folder is refused."""
    if os.path.basename(name) != name or name in ("", ".", ".."):
        raise ValueError(f"{name} is not the name of a file in the folder")
    return os.path.join(folder, name)


def may_change(image, instead_of):
    """Only an Item without a picture, or with one at the address that is gone."""
    return not image or instead_of in image


def parse(argv):
    options = {"--instead-of": None, "--kept": None, "--take-back": None}
    args, apply, it = [], False, iter(argv)
    for arg in it:
        if arg == "--apply":
            apply = True
        elif arg in options:
            options[arg] = next(it, None)
            if not options[arg]:
                raise SystemExit(f"{arg} needs a value")
        elif arg.startswith("--"):
            raise SystemExit(f"unknown option {arg}")
        else:
            args.append(arg)
    if options["--take-back"]:
        if len(args) != 1 or options["--instead-of"] or options["--kept"]:
            raise SystemExit("usage: item_pictures.py <site> --take-back old.csv [--apply]")
    elif len(args) != 3 or not options["--instead-of"] or (apply and not options["--kept"]):
        raise SystemExit("usage: item_pictures.py <site> list.csv <folder> --instead-of <text> [--apply --kept old.csv]")
    return args, apply, options


def load(argv):
    """What is to be done, read and checked before the site is opened: (site, rows, contents, apply, options)."""
    args, apply, options = parse(argv)
    back = options["--take-back"]
    with open(back or args[1], encoding="utf-8-sig", newline="") as handle:
        rows = read_list(handle, KEPT if back else ("item_code", "file"))
    contents = {}
    if not back:
        for name in sorted({row["file"] for row in rows}):
            with open(picture_path(args[2], name), "rb") as handle:
                contents[name] = handle.read()
            if not kind_of(contents[name]):
                raise ValueError(f"{name} is not a picture")
        if apply and os.path.exists(options["--kept"]):
            raise ValueError(f"{options['--kept']} is there already: name a new file")
    return args[0], rows, contents, apply, options


def keep_file(frappe, name, content):
    """The address of a picture in the site's own public files. The same content is kept once by Frappe."""
    doc = frappe.get_doc(
        {"doctype": "File", "file_name": os.path.splitext(name)[0] + kind_of(content), "is_private": 0, "content": content}
    ).insert()
    return doc.file_url


def main(argv):
    try:
        site, rows, contents, apply, options = load(argv)
    except (OSError, ValueError) as error:
        say(f"FAILED: {error}; nothing written")
        return 1
    back = bool(options["--take-back"])
    import frappe

    frappe.init(site=site, sites_path=".")
    frappe.connect()
    done, kept = 0, None
    try:
        frappe.set_user("Administrator")
        say(f"site {site}: {'APPLY' if apply else 'DRY RUN (reading only)'}; lines in the list: {len(rows)}")
        images = dict(frappe.get_all("Item", fields=["name", "image"], as_list=True, limit_page_length=0))
        urls, listed, changed = {}, [], 0
        if apply and not back:
            kept = open(options["--kept"], "x", encoding="utf-8", newline="")  # noqa: SIM115 - closed below
            writer = csv.writer(kept)
            writer.writerow(KEPT)
        for row in rows:
            code = row["item_code"]
            if code not in images:
                listed.append(f"{code}: no Item has this code")
                continue
            old = images[code] or ""
            if back and old != row["new"]:
                listed.append(f"{code}: has another picture now, left as it is")
                continue
            if not back and not may_change(old, options["--instead-of"]):
                listed.append(f"{code}: has a picture of its own, left as it is")
                continue
            changed += 1
            if not apply:
                continue
            if back:
                new = row["old"]
            else:
                if row["file"] not in urls:
                    urls[row["file"]] = keep_file(frappe, row["file"], contents[row["file"]])
                new = urls[row["file"]]
                # Written before the Item is: a run that stops leaves a list with a line too many, never one too few.
                writer.writerow((code, old, new))
                kept.flush()
            frappe.db.set_value("Item", code, "image", new, update_modified=False)
            done += 1
            if done % BATCH == 0:
                frappe.db.commit()
        if apply:
            frappe.db.commit()
        say(f"Items with {'their old address again' if back else 'a picture'}: {changed} {'written' if apply else 'would be written'}")
        if not back:
            used = {row["file"] for row in rows}
            say(f"Picture files: {len(used)}, together {sum(len(contents[name]) for name in used) / 1048576:.1f} MB")
        for line in listed:
            say(f"LISTED: {line}")
        say("Written." if apply else "Nothing was written.")
        return 2 if listed else 0
    except Exception as error:  # noqa: BLE001 - one line for the person running it
        frappe.db.rollback()
        whole = done - done % BATCH
        say(f"STOPPED: {error}; {whole} Items were written before this" if whole else f"FAILED: {error}; nothing written")
        return 1
    finally:
        if kept:
            kept.close()
        frappe.db.rollback()
        frappe.destroy()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
