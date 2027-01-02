"""Tests of receipt_templates.py without a site. Run: python -m unittest erpnext/receipts/test_receipt_templates.py"""

import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(__file__))
import receipt_templates as rt  # noqa: E402


class Formats(unittest.TestCase):
	def test_four_formats_two_doctypes(self):
		names = [(n, d) for n, d, _ in rt.wanted_formats()]
		self.assertEqual(
			names,
			[
				("Shop receipt", "Sales Invoice"),
				("Shop receipt (POS Invoice)", "POS Invoice"),
				("Shop receipt, by business", "Sales Invoice"),
				("Shop receipt, by business (POS Invoice)", "POS Invoice"),
			],
		)

	def test_templates_name_the_shop_only(self):
		for _, _, html in rt.wanted_formats():
			self.assertIn("doc.company", html)
			self.assertIn("company.tax_id", html)
			self.assertEqual(html.count(">TIN "), 1)  # printed once, the shop's

	def test_by_business_groups_by_owner_or_cost_centre(self):
		html = dict((n, h) for n, _, h in rt.wanted_formats())["Shop receipt, by business"]
		self.assertIn('"owning_company"', html)
		self.assertIn('"Businesses"', html)
		self.assertIn("Subtotal", html)

	def test_same_html_ignores_outer_space(self):
		self.assertTrue(rt.same_html(" a\n", "a"))
		self.assertFalse(rt.same_html("a", "b"))


class OwnerField(unittest.TestCase):
	"""The owner named on an item does not hide it from a login that is kept to another company."""

	def _run(self, have, apply):
		frappe, run = mock.MagicMock(), rt.Run(apply, False)
		frappe.db.get_value.return_value = have
		made = mock.MagicMock()
		modules = {"frappe.custom.doctype.custom_field.custom_field": mock.MagicMock(create_custom_field=made)}
		for part in ("frappe", "frappe.custom", "frappe.custom.doctype", "frappe.custom.doctype.custom_field"):
			modules[part] = mock.MagicMock()
		with mock.patch.dict(sys.modules, modules), mock.patch.object(rt, "say"):
			rt.ensure_owner_field(frappe, run)
		return frappe, run, made

	def test_a_new_field_hides_nothing(self):
		_frappe, run, made = self._run(None, apply=True)
		self.assertEqual(run.changes, 1)
		self.assertEqual(made.call_args.args[1]["ignore_user_permissions"], 1)

	def test_a_field_made_before_is_put_right(self):
		old = mock.Mock(ignore_user_permissions=0)
		frappe, run, made = self._run(old, apply=True)
		doc = frappe.get_doc.return_value
		self.assertEqual((run.changes, doc.ignore_user_permissions), (1, 1))
		doc.save.assert_called_once()
		made.assert_not_called()

	def test_a_dry_run_says_so_and_writes_nothing(self):
		frappe, run, _made = self._run(mock.Mock(ignore_user_permissions=0), apply=False)
		self.assertEqual(run.changes, 1)
		frappe.get_doc.assert_not_called()

	def test_a_right_field_is_left(self):
		frappe, run, _made = self._run(mock.Mock(ignore_user_permissions=1), apply=True)
		self.assertEqual((run.changes, run.right), (0, 1))
		frappe.get_doc.assert_not_called()


class Parse(unittest.TestCase):
	def test_till_needs_use(self):
		with self.assertRaises(SystemExit):
			rt.parse(["s", "--till", "Nmai"])
		self.assertEqual(rt.parse(["s", "--till", "T", "--use", "Shop receipt", "--apply"]), ("s", True, False, "T", "Shop receipt"))


if __name__ == "__main__":
	unittest.main()
