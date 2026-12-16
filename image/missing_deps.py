"""Print the requirements of an app's pyproject.toml that the image does not have yet.

The base image's own versions win: a requirement the base already satisfies by name (for
example a newer google-api-python-client that Frappe brings) is kept as it is, so adding an
extra Frappe app never moves a package Frappe or the other apps were built and tested with.
"""

import sys
import tomllib
from importlib.metadata import PackageNotFoundError, version

try:
    from packaging.requirements import Requirement
except ImportError:  # pip always carries its own copy
    from pip._vendor.packaging.requirements import Requirement

with open(sys.argv[1], "rb") as handle:
    dependencies = tomllib.load(handle)["project"].get("dependencies", [])

for line in dependencies:
    try:
        version(Requirement(line).name)
    except PackageNotFoundError:
        print(line)
