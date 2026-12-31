"""Let browsers keep Frappe's built screen files for a year.

A built file has a code of its content in its name (desk.bundle.642UZVVF.js), so a new version is
a new address and an old copy can never be shown by mistake. Frappe's nginx page says nothing about
how long to keep them. Files without such a code are left as they are.

Used by image/Dockerfile: cache_headers.py <nginx template>. Stops when the template has changed.
"""

import sys

BEFORE = """	location /assets {
		try_files $uri =404;
	}
"""
# In a location with its own add_header, nginx drops the server's; so the security headers are named again.
BUILT = r"""	location ~ "^/assets/.+\.bundle\.[A-Z0-9]{8}\.(js|css)$" {
		include /etc/nginx/snippets/security_headers.conf;
		add_header Cache-Control "public, max-age=31536000, immutable";
		try_files $uri =404;
	}

"""


def with_caching(template):
    if BUILT in template:
        return template
    if template.count(BEFORE) != 1:
        raise SystemExit(
            "The nginx template is not the one this was written for: look at it again."
        )
    return template.replace(BEFORE, BUILT + BEFORE)


if __name__ == "__main__":
    path = sys.argv[1]
    with open(path) as f:
        new = with_caching(f.read())
    with open(path, "w") as f:
        f.write(new)
