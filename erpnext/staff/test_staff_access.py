import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import staff_access as access

LOGINS = {"a@x": {"enabled": 1}, "off@x": {"enabled": 0}, "robot@x": {"enabled": 1, "api_key": "k"}}
ROLES = {"Employee Self-Service": ["Employee"], "Buyer": ["Purchase User"], "HR Officer": ["HR User"]}


def line(login="a@x", profiles="Buyer", companies="One"):
	return access.read_list([{"login": login, "profiles": profiles, "companies": companies}])[0]


def wrong(*lines):
	return access.problems(list(lines), LOGINS, ROLES, ["One", "Two"])


class List(unittest.TestCase):
	def test_a_good_line(self):
		self.assertEqual(wrong(line(profiles="Buyer; HR Officer", companies="Two;One")), [])
		self.assertEqual(wrong(line(companies="ALL")), [])

	def test_an_empty_line_is_passed_over(self):
		self.assertEqual(access.read_list([{"login": "", "profiles": " ", "companies": None}]), [])

	def test_what_is_refused(self):
		for bad in (
			line("nobody@x"), line("off@x"), line("robot@x"), line("Administrator"), line(""), line(profiles="Chief"),
			line(profiles=""), line(companies=""), line(companies="Three"), line(companies="ALL;One"),
		):  # fmt: skip
			self.assertTrue(wrong(bad), bad)
		self.assertTrue(wrong(line(), line()))


class Goods(unittest.TestCase):
	def test_nobody_is_kept_to_a_company_while_that_hides_the_goods_it_sells(self):
		one, every = {"companies": ["One"]}, {"companies": [access.ALL]}
		hides, shows = {"ignore_user_permissions": 0}, {"ignore_user_permissions": 1}
		self.assertIn("receipt_templates.py", access.hides_items([every, one], hides)[0])
		for plan, field in (([every], hides), ([one], shows), ([one], None)):
			self.assertEqual(access.hides_items(plan, field), [])


class Target(unittest.TestCase):
	def test_an_employee_gets_the_profile_of_everybody_and_sees_only_their_own_record(self):
		goal = access.target(line(companies="Two;One"), "E1", ROLES)
		self.assertEqual(goal["profiles"], ["Employee Self-Service", "Buyer"])
		self.assertEqual(goal["roles"], ["Employee", "Purchase User"])
		self.assertEqual(goal["limits"], [("Company", "Two", 1), ("Company", "One", 0), ("Employee", "E1", 0)])

	def test_hr_works_on_everybodys_record_within_the_company(self):
		self.assertEqual(access.target(line(profiles="HR Officer"), "E1", ROLES)["limits"], [("Company", "One", 1)])

	def test_a_login_without_an_employee(self):
		goal = access.target(line(profiles="Employee Self-Service;Buyer", companies="ALL"), None, ROLES)
		self.assertEqual((goal["profiles"], goal["limits"]), (["Buyer"], []))

	def test_somebody_must_be_left_to_administer(self):
		now = {"Administrator": ["System Manager"], "a@x": ["System Manager"], "b@x": ["Sales User"]}
		self.assertEqual(access.administrators_left(now, {}), ["a@x"])
		self.assertEqual(access.administrators_left(now, {"a@x": ["Purchase User"]}), [])


if __name__ == "__main__":
	unittest.main()
