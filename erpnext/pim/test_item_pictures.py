"""Tests of item_pictures.py with a stand-in for Frappe. Run: python -m unittest erpnext/pim/test_item_pictures.py"""

import contextlib
import io
import os
import sys
import tempfile
import types
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(__file__))
import item_pictures as s

JPG = b"\xff\xd8\xff\xe0 one"
PNG = b"\x89PNG\r\n\x1a\n two"
GONE = "https://gone.example/a.jpg"


class Site:
    """What the script uses of Frappe: Items with a picture, files, and what is written when."""

    def __init__(self, items, fail_at=None):
        self.items, self.saved, self.files, self.fail_at = dict(items), dict(items), [], fail_at
        self.writes = 0

    def module(self):
        def set_value(doctype, name, field, value, update_modified):
            assert (doctype, field, update_modified) == ("Item", "image", False)
            self.writes += 1
            if self.writes == self.fail_at:
                raise RuntimeError("no space")
            self.items[name] = value

        def commit():
            self.saved = dict(self.items)

        def rollback():
            self.items = dict(self.saved)

        def get_doc(values):
            def insert():
                self.files.append(values["file_name"])
                return types.SimpleNamespace(file_url=f"/files/{values['file_name']}")

            return types.SimpleNamespace(insert=insert)

        nothing = lambda *args, **more: None
        return types.SimpleNamespace(
            init=nothing,
            connect=nothing,
            destroy=nothing,
            set_user=nothing,
            get_all=lambda *args, **more: list(self.items.items()),
            get_doc=get_doc,
            db=types.SimpleNamespace(set_value=set_value, commit=commit, rollback=rollback),
        )


class Pictures(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = folder.name
        self.put("one.jpg", JPG)
        self.put("two.webp", PNG)
        self.kept = os.path.join(self.folder, "old.csv")

    def put(self, name, content):
        with open(os.path.join(self.folder, name), "wb") as handle:
            handle.write(content)

    def listed(self, *lines):
        self.put("list.csv", "\n".join(("item_code,file", *lines)).encode())
        return os.path.join(self.folder, "list.csv")

    def run_it(self, site, *args):
        out = io.StringIO()
        with mock.patch.dict(sys.modules, {"frappe": site.module()}), contextlib.redirect_stdout(out):
            code = s.main(["a.site", *args])
        return code, out.getvalue()

    def give(self, site, path, *more):
        return self.run_it(site, path, self.folder, "--instead-of", "gone.example", *more)

    def test_a_dry_run_writes_nothing(self):
        site = Site({"A": GONE})
        code, said = self.give(site, self.listed("A,one.jpg"))
        self.assertEqual((code, site.items, site.files), (0, {"A": GONE}, []))
        self.assertIn("a picture: 1 would be written", said)
        self.assertFalse(os.path.exists(self.kept))

    def test_only_an_empty_or_gone_picture_is_replaced_and_a_file_is_kept_once(self):
        site = Site({"A": GONE, "B": None, "C": "/files/own.jpg", "D": GONE})
        path = self.listed("A,one.jpg", "B,one.jpg", "C,one.jpg", "D,two.webp", "E,one.jpg")
        code, said = self.give(site, path, "--apply", "--kept", self.kept)
        self.assertEqual(code, 2)
        # The ending is the one of what the file holds, not of its name.
        self.assertEqual(site.files, ["one.jpg", "two.png"])
        self.assertEqual(site.saved, {"A": "/files/one.jpg", "B": "/files/one.jpg", "C": "/files/own.jpg", "D": "/files/two.png"})
        self.assertIn("C: has a picture of its own", said)
        self.assertIn("E: no Item has this code", said)
        # A second run finds nothing to change, and going back leaves a picture chosen since.
        self.assertIn("a picture: 0 would be written", self.give(site, path)[1])
        site.items["D"] = site.saved["D"] = "/files/chosen.jpg"
        code, said = self.run_it(site, "--take-back", self.kept, "--apply")
        self.assertEqual(code, 2)
        self.assertEqual(site.saved, {"A": GONE, "B": "", "C": "/files/own.jpg", "D": "/files/chosen.jpg"})

    def test_a_run_that_fails_says_how_many_were_written(self):
        items = {f"I{at}": GONE for at in range(60)}
        site = Site(items, fail_at=55)
        code, said = self.give(site, self.listed(*(f"{name},one.jpg" for name in items)), "--apply", "--kept", self.kept)
        self.assertEqual(code, 1)
        self.assertIn("50 Items were written before this", said)
        self.assertEqual(sum(image != GONE for image in site.saved.values()), 50)

    def test_what_is_no_picture_or_not_in_the_folder_is_refused_before_anything_is_written(self):
        self.put("page.jpg", b"<html>Not found</html>")
        for line in ("A,page.jpg", "A,../one.jpg", "A,missing.jpg", "A,", "A,one.jpg\nA,two.webp"):
            site = Site({"A": GONE})
            code, said = self.give(site, self.listed(line), "--apply", "--kept", self.kept)
            self.assertEqual((code, site.files, site.writes), (1, [], 0), line)
            self.assertIn("nothing written", said)
        # The list of old pictures of an earlier run is never written over.
        self.put("old.csv", b"x")
        self.assertEqual(self.give(Site({"A": GONE}), self.listed("A,one.jpg"), "--apply", "--kept", self.kept)[0], 1)

    def test_the_options_that_must_be_there(self):
        for argv in (["s", "l.csv", "f"], ["s", "l.csv", "f", "--instead-of", "x", "--apply"], ["s", "--take-back", "o", "--kept", "k"], ["s", "l.csv", "f", "--wat"]):
            with self.assertRaises(SystemExit):
                s.parse(argv)


if __name__ == "__main__":
    unittest.main()
