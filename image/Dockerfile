# The CETECH suite image: the full base (Frappe 16 and the ten Frappe apps) with cetech_pim
# and cetech_commerce_bridge put into it, each at one tagged version.
#
# Built by .github/workflows/suite-image.yml from a manifest in release/manifests/. The base is
# named by digest, so Frappe and the other apps cannot move by accident; only the two CETECH
# app folders are new.
#
#   ctx/cetech_pim/                 git archive of cetech_pim at its tag (no CLAUDE.md, .github, dev)
#   ctx/cetech_commerce_bridge/     git archive of cetech_commerce_bridge at its tag (same)
#   ctx/frappe_apps/<app>/          each extra Frappe app the manifest names (frappe_apps), at its
#                                   pinned commit; today offsite_backups, which production uses.
#                                   Its Python dependencies are installed without changing any
#                                   package already in the base (constraints = the base's versions).
ARG BASE
FROM ${BASE}
ARG PIM_VERSION
ARG BRIDGE_VERSION
USER frappe
WORKDIR /home/frappe/frappe-bench
RUN rm -rf apps/cetech_pim apps/cetech_commerce_bridge assets/cetech_commerce_bridge \
      env/lib/python3.*/site-packages/cetech_pim-*.dist-info \
      env/lib/python3.*/site-packages/cetech_commerce_bridge-*.dist-info \
 && mkdir apps/cetech_pim apps/cetech_commerce_bridge
COPY --chown=frappe:root ctx/cetech_pim/ apps/cetech_pim/
COPY --chown=frappe:root ctx/cetech_commerce_bridge/ apps/cetech_commerce_bridge/
COPY --chown=frappe:root ctx/frappe_apps/ /tmp/frappe_apps/
COPY --chown=frappe:root ctx/missing_deps.py /tmp/missing_deps.py
RUN set -e; for dir in /tmp/frappe_apps/*/; do \
      [ -d "$dir" ] || continue; app="$(basename "$dir")"; \
      rm -rf "apps/$app" env/lib/python3.*/site-packages/${app}-*.dist-info; cp -r "$dir" "apps/$app"; \
      env/bin/python -m pip freeze --exclude-editable | grep '==' > /tmp/base-constraints.txt; \
      env/bin/python -m pip install --no-cache-dir --no-deps -e "apps/$app"; \
      env/bin/python /tmp/missing_deps.py "apps/$app/pyproject.toml" > /tmp/missing-deps.txt; \
      if [ -s /tmp/missing-deps.txt ]; then \
        env/bin/python -m pip install --no-cache-dir -c /tmp/base-constraints.txt -r /tmp/missing-deps.txt; \
      fi; \
      grep -qx "$app" sites/apps.txt || echo "$app" >> sites/apps.txt; \
      env/bin/python -c "import $app"; \
    done; rm -rf /tmp/frappe_apps /tmp/base-constraints.txt /tmp/missing-deps.txt /tmp/missing_deps.py
RUN env/bin/python -m pip install --no-cache-dir --no-deps -e apps/cetech_pim -e apps/cetech_commerce_bridge \
 && for app in cetech_pim cetech_commerce_bridge; do \
      { test -L assets/$app || ln -s /home/frappe/frappe-bench/apps/$app/$app/public assets/$app; } \
      && { grep -qx $app sites/apps.txt || echo $app >> sites/apps.txt; }; \
    done \
 && env/bin/python -c "import cetech_pim as p, cetech_commerce_bridge as b, importlib.metadata as m; assert p.__version__ == '${PIM_VERSION}' == m.version('cetech_pim'), p.__version__; assert b.__version__ == '${BRIDGE_VERSION}' == m.version('cetech_commerce_bridge'), b.__version__" \
 && test -f assets/cetech_pim/js/pim_form_guidance.js \
 && test -d assets/cetech_commerce_bridge/js
# A browser keeps each page's script until the site's build mark changes, and Frappe takes that mark
# from the time of assets/assets.json. The base wrote that file once, so every suite image carried
# the same mark and staff went on seeing an older page after an update (found on staging, 26 Dec
# 2026). Each image now gets its own mark.
RUN touch assets/assets.json
# Browsers may keep the built screen files, which carry a code of their content in the name, for a year.
USER root
COPY ctx/cache_headers.py /tmp/cache_headers.py
RUN python3 /tmp/cache_headers.py /templates/nginx/frappe.conf.template && rm /tmp/cache_headers.py
USER frappe
LABEL org.opencontainers.image.title="cetech-frappe-suite" \
      cetech.pim.version="${PIM_VERSION}" \
      cetech.bridge.version="${BRIDGE_VERSION}"
