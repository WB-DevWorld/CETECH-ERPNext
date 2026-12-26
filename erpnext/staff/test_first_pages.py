"""Tests of the decisions in first_pages.py. Run: python -m unittest erpnext/staff/test_first_pages.py"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(__file__))
import first_pages as fp  # noqa: E402

QUEUE = "/desk/store-home"
TILL = "/desk/point-of-sale"
# the roles "Orders and Shops" is open to, as the store app ships it
OPEN_TO = {"Sales User", "Sales Manager", "Purchase User", "Purchase Manager", "Stock User", "Stock Manager", "System Manager"}


def role(name="Purchase User", home_page=None, disabled=0, desk_access=1):
	return {"name": name, "home_page": home_page, "disabled": disabled, "desk_access": desk_access}


def person(name, roles, workspace="", default_app=""):
	return {"name": name, "roles": set(roles), "workspace": workspace, "default_app": default_app}


class TheDefaults(unittest.TestCase):
	def test_every_default_is_a_page_of_the_desk_and_no_role_everybody_holds(self):
		for name, path in fp.PAGES.items():
			self.assertTrue(fp.page_of(path), path)
			self.assertNotIn(name, fp.EVERYBODY)

	def test_accounts_are_among_them_and_marked_as_let_in_only_with_payments(self):
		# From the store app's release after 0.32.0 "Orders and Shops" is open to accounts, where a shop makes draft Payment Entries
		for name in ("Accounts User", "Accounts Manager"):
			self.assertEqual(fp.PAGES[name], QUEUE)
			self.assertTrue(fp.needs_payments(name, QUEUE))
			self.assertTrue(fp.needs_payments(name, " desk/store-home/ "))
			# another page of theirs has no such condition
			self.assertFalse(fp.needs_payments(name, TILL))
		for name in ("Sales User", "Purchase User", "Stock User", "Stock Manager"):
			self.assertFalse(fp.needs_payments(name, QUEUE))


class TillStaff(unittest.TestCase):
	# the till's page as ERPNext ships it, and with the cashier's role let in by a Custom Role
	TILL_OPEN_TO = {"Sales User", "Sales Manager", "Accounts User", "Accounts Manager"}
	WITH_CASHIER = TILL_OPEN_TO | {fp.CASHIER}

	def test_the_cashiers_role_goes_to_the_till_by_default(self):
		self.assertEqual(fp.CASHIER, "CETECH POS Cashier")
		self.assertEqual(fp.PAGES[fp.CASHIER], TILL)
		self.assertFalse(fp.needs_payments(fp.CASHIER, TILL))
		self.assertEqual(fp.parse(["a.site"])[4][fp.CASHIER], TILL)

	def test_it_is_set_where_the_site_has_the_role_and_the_till_is_open_to_it(self):
		self.assertEqual(fp.decide(TILL, role(fp.CASHIER), self.WITH_CASHIER), ("set", ""))
		self.assertEqual(fp.decide(TILL, role(fp.CASHIER, home_page=TILL), self.WITH_CASHIER), ("right", ""))

	def test_where_the_till_is_not_open_to_it_the_role_is_left(self):
		what, why = fp.decide(TILL, role(fp.CASHIER), self.TILL_OPEN_TO)
		self.assertEqual(what, "left")
		self.assertIn("point-of-sale is not open to this role", why)

	def test_a_site_without_the_role_is_told_plainly_and_only_for_this_default(self):
		self.assertTrue(fp.said_plainly(fp.CASHIER, None))
		self.assertFalse(fp.said_plainly(fp.CASHIER, role(fp.CASHIER)))
		# a role of ERPNext that is missing stays a thing for a person to look at
		self.assertFalse(fp.said_plainly("Stock User", None))
		self.assertFalse(fp.said_plainly("Till Staff", None))

	def test_the_way_back_empties_the_till_only_where_it_is_the_till(self):
		self.assertEqual(fp.take_back(TILL, role(fp.CASHIER, home_page=TILL)), ("empty", ""))
		self.assertEqual(fp.take_back(TILL, role(fp.CASHIER, home_page=QUEUE))[0], "left")


class Accounts(unittest.TestCase):
	OPEN_FROM_0_33 = OPEN_TO | {"Accounts User", "Accounts Manager"}

	def test_on_a_store_app_whose_page_is_not_open_to_accounts_the_role_is_left(self):
		what, why = fp.decide(QUEUE, role("Accounts User"), OPEN_TO)
		self.assertEqual(what, "left")
		self.assertIn("not open to this role", why)

	def test_where_no_shop_makes_payment_entries_the_role_is_left_and_told_why(self):
		what, why = fp.decide(QUEUE, role("Accounts User"), self.OPEN_FROM_0_33, lacking=fp.NO_PAYMENTS)
		self.assertEqual(what, "left")
		self.assertIn("Make Payment Entries", why)
		# also with --replace, and also when the page is already there: the run says so and leaves it
		self.assertEqual(fp.decide(QUEUE, role("Accounts User", home_page="/desk/accounting"), self.OPEN_FROM_0_33, True, fp.NO_PAYMENTS)[0], "left")
		self.assertEqual(fp.decide(QUEUE, role("Accounts Manager", home_page=QUEUE), self.OPEN_FROM_0_33, lacking=fp.NO_PAYMENTS)[0], "left")

	def test_where_a_shop_makes_them_the_role_gets_the_page(self):
		self.assertEqual(fp.decide(QUEUE, role("Accounts User"), self.OPEN_FROM_0_33), ("set", ""))
		self.assertEqual(fp.decide(QUEUE, role("Accounts Manager", home_page=QUEUE), self.OPEN_FROM_0_33), ("right", ""))

	def test_a_missing_role_or_page_is_said_before_the_payments(self):
		self.assertEqual(fp.decide(QUEUE, None, self.OPEN_FROM_0_33, lacking=fp.NO_PAYMENTS), ("left", "the site has no such role"))
		self.assertIn("no page store-home", fp.decide(QUEUE, role("Accounts User"), None, lacking=fp.NO_PAYMENTS)[1])


class Addresses(unittest.TestCase):
	def test_the_page_of_an_address(self):
		self.assertEqual(fp.page_of("/desk/store-home"), "store-home")
		self.assertEqual(fp.page_of(" /desk/point-of-sale "), "point-of-sale")

	def test_only_a_page_of_the_desk_counts(self):
		for bad in ("", None, "/desk", "/desk/", "desk/store-home", "/app/store-home", "/desk/a/b", "/desk/store home", "https://example.com/desk/x", "/desk/../x"):
			self.assertIsNone(fp.page_of(bad), bad)

	def test_strokes_and_spaces_around_do_not_make_another_page(self):
		self.assertTrue(fp.same("/desk/store-home", "desk/store-home/"))
		self.assertTrue(fp.same(" /desk/store-home ", "/desk/store-home"))
		self.assertFalse(fp.same("/desk/store-home", "/desk/point-of-sale"))
		self.assertFalse(fp.same("", "/desk/store-home"))


class TypedPairs(unittest.TestCase):
	def test_pairs_are_read(self):
		self.assertEqual(
			fp.read_pairs("Till Staff=/desk/point-of-sale, Sales User = /desk/store-home"),
			{"Till Staff": TILL, "Sales User": QUEUE},
		)
		self.assertEqual(fp.read_pairs(""), {})

	def test_one_fault_refuses_the_whole_option_and_names_every_fault(self):
		with self.assertRaises(SystemExit) as refused:
			fp.read_pairs("Till Staff=/desk/point-of-sale,Buyer,All=/desk/store-home,Clerk=/app/x,=/desk/x")
		said = str(refused.exception)
		self.assertIn("REFUSED", said)
		self.assertIn('"Buyer" is not Role=/desk/page', said)
		self.assertIn("All is held by everybody", said)
		self.assertIn('"/app/x" for Clerk is not a page of the desk', said)
		self.assertIn('"=/desk/x" is not Role=/desk/page', said)
		self.assertIn("Nothing done", said)

	def test_a_role_everybody_holds_is_refused(self):
		for name in ("All", "Desk User", "Guest", "Administrator"):
			with self.assertRaises(SystemExit):
				fp.read_pairs(f"{name}=/desk/store-home")

	def test_one_role_with_two_pages_is_refused(self):
		with self.assertRaises(SystemExit) as refused:
			fp.read_pairs("Till Staff=/desk/point-of-sale,Till Staff=/desk/store-home")
		self.assertIn("Till Staff is given two pages", str(refused.exception))

	def test_only_narrows_and_refuses_a_role_without_a_page(self):
		pairs = {**fp.PAGES, "Till Staff": TILL}
		self.assertEqual(fp.chosen(pairs, []), pairs)
		self.assertEqual(fp.chosen(pairs, ["Till Staff", "Stock User"]), {"Till Staff": TILL, "Stock User": QUEUE})
		with self.assertRaises(SystemExit) as refused:
			fp.chosen(pairs, ["Website Manager"])
		self.assertIn("Website Manager", str(refused.exception))

	def test_also_may_give_one_of_the_defaults_another_page(self):
		site, apply, replace, back, pairs = fp.parse(["a.site", "--also", "Sales User=/desk/point-of-sale"])
		self.assertEqual((site, apply, replace, back), ("a.site", False, False, False))
		self.assertEqual(pairs["Sales User"], TILL)
		self.assertEqual(pairs["Stock User"], QUEUE)

	def test_the_options(self):
		self.assertEqual(fp.parse(["a.site", "--apply", "--replace"])[1:4], (True, True, False))
		self.assertEqual(fp.parse(["a.site", "--take-back"])[1:4], (False, False, True))
		self.assertEqual(list(fp.parse(["a.site", "--only", "Stock User"])[4]), ["Stock User"])
		for bad in ([], ["a.site", "b.site"], ["a.site", "--aply"], ["a.site", "--also"], ["a.site", "--replace", "--take-back"]):
			with self.assertRaises(SystemExit):
				fp.parse(bad)


class OneRole(unittest.TestCase):
	def test_a_role_without_a_home_page_gets_it(self):
		self.assertEqual(fp.decide(QUEUE, role(), OPEN_TO), ("set", ""))
		self.assertEqual(fp.decide(QUEUE, role(home_page="  "), OPEN_TO), ("set", ""))

	def test_a_role_that_has_it_is_right(self):
		self.assertEqual(fp.decide(QUEUE, role(home_page=QUEUE), OPEN_TO), ("right", ""))
		self.assertEqual(fp.decide(QUEUE, role(home_page="desk/store-home"), OPEN_TO), ("right", ""))

	def test_what_a_person_set_is_left_unless_replace(self):
		what, why = fp.decide(QUEUE, role(home_page="/desk/stock"), OPEN_TO)
		self.assertEqual(what, "left")
		self.assertIn("a person set the Home Page /desk/stock", why)
		self.assertEqual(fp.decide(QUEUE, role(home_page="/desk/stock"), OPEN_TO, replace=True), ("set", "/desk/stock"))

	def test_a_role_the_site_lacks_or_has_switched_off_is_left(self):
		self.assertEqual(fp.decide(QUEUE, None, OPEN_TO), ("left", "the site has no such role"))
		self.assertEqual(fp.decide(QUEUE, role(disabled=1), OPEN_TO), ("left", "the role is switched off"))
		self.assertEqual(fp.decide(QUEUE, role(desk_access=0), OPEN_TO), ("left", "its holders do not work at the desk"))

	def test_a_page_the_site_lacks_is_left(self):
		self.assertEqual(fp.decide(QUEUE, role(), None), ("left", "the site has no page store-home"))

	def test_a_page_not_open_to_the_role_is_left_even_with_replace(self):
		for replace in (False, True):
			what, why = fp.decide(QUEUE, role("Accounts User"), OPEN_TO, replace)
			self.assertEqual(what, "left")
			self.assertIn("not open to this role", why)

	def test_a_page_open_to_everybody_takes_any_role(self):
		self.assertEqual(fp.decide("/desk/a-page", role("Accounts User"), set()), ("set", ""))


class TheWayBack(unittest.TestCase):
	def test_only_the_page_this_script_sets_is_emptied(self):
		self.assertEqual(fp.take_back(QUEUE, role(home_page=QUEUE)), ("empty", ""))
		self.assertEqual(fp.take_back(QUEUE, role(home_page="desk/store-home")), ("empty", ""))
		self.assertEqual(fp.take_back(QUEUE, role()), ("right", ""))
		what, why = fp.take_back(QUEUE, role(home_page="/desk/stock"))
		self.assertEqual(what, "left")
		self.assertIn("/desk/stock", why)
		self.assertEqual(fp.take_back(QUEUE, None)[0], "left")


class WhereAPersonLands(unittest.TestCase):
	PAGES = {"Purchase User": QUEUE, "Stock User": "desk/store-home", "Till Staff": TILL}

	def test_by_the_role(self):
		self.assertEqual(fp.lands({"Purchase User"}, self.PAGES), ("pages", [QUEUE]))
		# two roles with the same page are one page, however the address was typed
		self.assertEqual(fp.lands({"Purchase User", "Stock User"}, self.PAGES), ("pages", [QUEUE]))

	def test_no_role_with_a_page_is_nowhere(self):
		self.assertEqual(fp.lands({"Accounts User"}, self.PAGES), ("nowhere", None))
		self.assertEqual(fp.lands(set(), self.PAGES), ("nowhere", None))

	def test_two_pages_are_both_named(self):
		self.assertEqual(fp.lands({"Stock User", "Till Staff"}, self.PAGES), ("pages", [TILL, QUEUE]))

	def test_a_default_workspace_comes_before_the_role(self):
		self.assertEqual(fp.lands({"Purchase User"}, self.PAGES, workspace="Buying"), ("workspace", "Buying"))

	def test_the_pim_comes_before_both(self):
		self.assertEqual(fp.lands({"Purchase User"}, self.PAGES, "Buying", "cetech_pim"), ("app", "the PIM's first page"))
		# another Default App is not looked at by a sign-in with name and password
		self.assertEqual(fp.lands({"Purchase User"}, self.PAGES, "", "erpnext"), ("pages", [QUEUE]))


class TheCount(unittest.TestCase):
	PAGES = {"Purchase User": QUEUE, "Stock User": QUEUE, "Till Staff": TILL}

	def test_people_are_counted_by_where_they_land_and_never_named(self):
		people = [
			person("a", ["Purchase User"]),
			person("b", ["Stock User", "Quality Manager"]),
			person("c", ["Till Staff"]),
			person("d", ["Accounts User"]),
			person("e", ["Accounts User"]),
			person("f", ["PIM Editor"], default_app="cetech_pim"),
			person("g", ["Purchase User"], workspace="Buying"),
			person("h", []),
		]
		lines, two = fp.count_up(people, self.PAGES)
		self.assertEqual(
			lines,
			[
				"1 land on /desk/point-of-sale",
				"2 land on /desk/store-home",
				"1 are sent to the PIM's first page by their Default App",
				"1 have a Default Workspace of their own, which comes before a role's page",
				"2 still land on the Desktop: no role of theirs has a Home Page (Accounts User)",
				"1 still land on the Desktop: no role of theirs has a Home Page (no role)",
			],
		)
		self.assertEqual(two, [])

	def test_a_person_with_two_pages_is_listed_for_a_person(self):
		lines, two = fp.count_up([person("clerk", ["Stock User", "Till Staff"])], self.PAGES)
		self.assertEqual(lines, [])
		self.assertEqual(len(two), 1)
		self.assertEqual(two[0][0], "clerk")
		self.assertIn("/desk/point-of-sale and /desk/store-home", two[0][1])

	def test_the_page_such_a_person_meets_is_the_first_of_their_roles_that_has_one(self):
		pages = {"Stock User": QUEUE, "Till Staff": TILL}
		self.assertEqual(fp.meets(["Quality Manager", "Till Staff", "Stock User", "All"], pages), ("Till Staff", TILL))
		self.assertEqual(fp.meets(["Stock User", "Till Staff"], pages), ("Stock User", QUEUE))
		# however the address was typed on the role
		self.assertEqual(fp.meets(["Stock User"], {"Stock User": "desk/store-home/"}), ("Stock User", QUEUE))
		self.assertIsNone(fp.meets(["Quality Manager"], pages))
		self.assertIsNone(fp.meets(None, pages))

	def test_a_manager_who_also_holds_the_cashiers_role_is_listed_with_the_page_they_would_meet(self):
		manager = person("manager", ["Stock User", "Till Staff", "Quality Manager"])
		manager["ordered"] = ["Quality Manager", "Till Staff", "Stock User", "All", "Guest", "Desk User"]
		lines, two = fp.count_up([manager], self.PAGES)
		self.assertEqual(lines, [])
		self.assertEqual(two[0][0], "manager")
		self.assertIn("/desk/point-of-sale and /desk/store-home", two[0][1])
		self.assertIn("they meet /desk/point-of-sale, through the role Till Staff", two[0][1])
		self.assertIn("may change", two[0][1])
		# the other order: the same person meets the other page
		manager["ordered"] = ["Stock User", "Till Staff"]
		self.assertIn("they meet /desk/store-home, through the role Stock User", fp.count_up([manager], self.PAGES)[1][0][1])
		# without the order nothing is claimed
		self.assertIn("not settled", fp.count_up([person("clerk", ["Stock User", "Till Staff"])], self.PAGES)[1][0][1])

	def test_many_roles_are_said_in_short(self):
		self.assertEqual(fp.in_short([]), "no role")
		self.assertEqual(fp.in_short({"B", "A"}), "A, B")
		self.assertEqual(fp.in_short("GFEDCBA"), "A, B, C, D, E and 2 more")

	def test_a_portal_home_is_named_instead_of_the_desktop(self):
		lines, _ = fp.count_up([person("d", ["Accounts User"])], self.PAGES, "/helpdesk (Portal Settings' Default Portal Home)")
		self.assertEqual(lines, ["1 still land on /helpdesk (Portal Settings' Default Portal Home): no role of theirs has a Home Page (Accounts User)"])


if __name__ == "__main__":
	unittest.main()
