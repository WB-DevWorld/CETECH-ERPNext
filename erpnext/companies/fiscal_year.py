"""The financial year of every company: 1 January to 31 December (Frank, 20 Dec 2026).

Frank agreed (20 Dec 2026, 19:13) to a calendar financial year for all companies, the same for the
shop and the businesses that supply it, and to the cut-over on 1 January 2027. In Ghana a company's
basis period is the calendar year unless the Commissioner-General agrees another, so the accountant
should confirm that no company has a different year agreed with GRA.

This script makes sure each year asked for (default 2026 and 2027) has an ERPNext Fiscal Year from
1 January to 31 December that every company can use:

- none covering the year: one is made, named after the year, with no company list (ERPNext then lets
  every company use it, including companies made later);
- one with those dates and a company list: each company missing from the list is added;
- one with those dates and no company list, or every company on it: already right;
- a year that overlaps with other dates (not 1 Jan to 31 Dec): listed for a person and left; nothing is
  made for that year (ERPNext would refuse an overlap, and the books may depend on it).

Run from the bench's `sites` folder, as plain Python (never with bench console), after a backup:

        ../env/bin/python /path/to/fiscal_year.py <site>                  # dry run, 2026 and 2027
        ../env/bin/python /path/to/fiscal_year.py <site> --apply
        ../env/bin/python /path/to/fiscal_year.py <site> --years 2027,2028 --apply

Exit codes: 0 finished; 1 refused or failed, nothing written; 2 finished with a year listed for a person.
"""

import sys
from datetime import date

YEARS = (2026, 2027)


def say(text):
    print(text, flush=True)


def calendar(year):
    return date(year, 1, 1), date(year, 12, 31)


def as_date(value):
    if isinstance(value, date):
        return value
    return date.fromisoformat(str(value)[:10])


def plan(year, fiscal_years, companies):
    """What to do for one year. fiscal_years: [{name, start, end, companies: [...]}, ...]; companies: all.

    Returns ("make", None), ("ok", name), ("add", (name, [missing])) or ("person", why)."""
    start, end = calendar(year)
    exact = [f for f in fiscal_years if as_date(f["start"]) == start and as_date(f["end"]) == end]
    others = [
        f for f in fiscal_years if f not in exact and as_date(f["start"]) <= end and as_date(f["end"]) >= start
    ]
    if others:
        names = ", ".join(f"{f['name']} ({f['start']} to {f['end']})" for f in others)
        return "person", f"other Fiscal Years overlap {year}: {names}"
    if not exact:
        return "make", None
    open_to_all = [f for f in exact if not f["companies"]]
    if open_to_all:
        return "ok", open_to_all[0]["name"]
    found = exact[0]
    missing = sorted(set(companies) - set(found["companies"]))
    if not missing:
        return "ok", found["name"]
    return "add", (found["name"], missing)


def parse(argv):
    args, apply, years = [], False, YEARS
    it = iter(argv)
    for arg in it:
        if arg == "--apply":
            apply = True
        elif arg == "--years":
            try:
                years = tuple(sorted({int(y) for y in next(it).split(",") if y.strip()}))
            except (StopIteration, ValueError) as error:
                raise SystemExit("--years takes years like 2026,2027") from error
        elif arg.startswith("--"):
            raise SystemExit(f"unknown option {arg}")
        else:
            args.append(arg)
    if len(args) != 1 or not years:
        raise SystemExit("usage: fiscal_year.py <site> [--years 2026,2027] [--apply]")
    return args[0], apply, years


def read(frappe):
    years = []
    for row in frappe.get_all(
        "Fiscal Year", filters={"disabled": 0}, fields=["name", "year_start_date", "year_end_date"]
    ):
        years.append(
            {
                "name": row.name,
                "start": row.year_start_date,
                "end": row.year_end_date,
                "companies": frappe.get_all(
                    "Fiscal Year Company", filters={"parent": row.name, "parenttype": "Fiscal Year"}, pluck="company"
                ),
            }
        )
    return years


def main(argv):
    site, apply, years = parse(argv)
    import frappe

    frappe.init(site=site, sites_path=".")
    frappe.connect()
    changes = listed = 0
    try:
        say(f"site {site}: {'APPLY' if apply else 'DRY RUN (reading only)'}; years {', '.join(map(str, years))}")
        companies = frappe.get_all("Company", pluck="name")
        for year in years:
            what, detail = plan(year, read(frappe), companies)
            start, end = calendar(year)
            if what == "ok":
                say(f"Fiscal Year {year} ({detail}, {start} to {end}, every company): already right")
            elif what == "person":
                listed += 1
                say(f"Fiscal Year {year}: LISTED ({detail}); left")
            elif what == "make":
                changes += 1
                say(f"Fiscal Year {year}: missing -> made, {start} to {end}, for every company: {'made' if apply else 'would make'}")
                if apply:
                    frappe.get_doc(
                        {"doctype": "Fiscal Year", "year": str(year), "year_start_date": start, "year_end_date": end}
                    ).insert(ignore_permissions=True)
            else:
                name, missing = detail
                changes += 1
                say(f"Fiscal Year {name}: add {', '.join(missing)}: {'added' if apply else 'would add'}")
                if apply:
                    doc = frappe.get_doc("Fiscal Year", name)
                    for company in missing:
                        doc.append("companies", {"company": company})
                    doc.save(ignore_permissions=True)
        if apply:
            frappe.db.commit()
        else:
            frappe.db.rollback()
        say(f"{'Applied' if apply else 'Dry run'}: {changes} {'changed' if apply else 'to change'}, {listed} listed.")
        return 2 if listed else 0
    except Exception as error:  # noqa: BLE001 - one line for the person running it, nothing kept
        frappe.db.rollback()
        say(f"FAILED: {error}; nothing written")
        return 1
    finally:
        frappe.destroy()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
