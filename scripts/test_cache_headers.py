import importlib.util
import re
import unittest
from pathlib import Path

PATH = Path(__file__).parents[1] / "image" / "cache_headers.py"
spec = importlib.util.spec_from_file_location("cache_headers", PATH)
cache_headers = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cache_headers)

TEMPLATE = "server {\n" + cache_headers.BEFORE + "}\n"


class TestCacheHeaders(unittest.TestCase):
    def test_adds_it_once_and_keeps_the_rest(self):
        new = cache_headers.with_caching(TEMPLATE)
        self.assertEqual(new.count("immutable"), 1)
        self.assertIn(cache_headers.BEFORE, new)
        self.assertIn("security_headers.conf", new)
        self.assertEqual(cache_headers.with_caching(new), new)

    def test_stops_at_another_template(self):
        with self.assertRaises(SystemExit):
            cache_headers.with_caching("server {}")

    def test_only_files_with_a_code_in_their_name(self):
        pattern = re.search(r'location ~ "(.+)" \{', cache_headers.BUILT).group(1)
        for path in (
            "/assets/frappe/dist/js/desk.bundle.642UZVVF.js",
            "/assets/erpnext/dist/css-rtl/erpnext.bundle.YUC2QG7J.css",
        ):
            self.assertTrue(re.match(pattern, path), path)
        for path in (
            "/assets/cetech_pim/js/pim_every_page.js",
            "/assets/frappe/js/desk.bundle.js",
        ):
            self.assertFalse(re.match(pattern, path), path)


if __name__ == "__main__":
    unittest.main()
