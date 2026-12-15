# The CETECH suite image: the full base (Frappe 16 and the ten Frappe apps) with cetech_pim
# and cetech_commerce_bridge put into it, each at one tagged version.
#
# Built by .github/workflows/suite-image.yml from a manifest in release/manifests/. The base is
# named by digest, so Frappe and the other apps cannot move by accident; only the two CETECH
# app folders are new.
#
#   ctx/cetech_pim/                 git archive of cetech_pim at its tag (no CLAUDE.md, .github, dev)
#   ctx/cetech_commerce_bridge/     git archive of cetech_commerce_bridge at its tag (same)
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
RUN env/bin/python -m pip install --no-cache-dir --no-deps -e apps/cetech_pim -e apps/cetech_commerce_bridge \
 && for app in cetech_pim cetech_commerce_bridge; do \
      { test -L assets/$app || ln -s /home/frappe/frappe-bench/apps/$app/$app/public assets/$app; } \
      && { grep -qx $app sites/apps.txt || echo $app >> sites/apps.txt; }; \
    done \
 && env/bin/python -c "import cetech_pim as p, cetech_commerce_bridge as b, importlib.metadata as m; assert p.__version__ == '${PIM_VERSION}' == m.version('cetech_pim'), p.__version__; assert b.__version__ == '${BRIDGE_VERSION}' == m.version('cetech_commerce_bridge'), b.__version__" \
 && test -f assets/cetech_pim/js/pim_form_guidance.js \
 && test -d assets/cetech_commerce_bridge/js
LABEL org.opencontainers.image.title="cetech-frappe-suite" \
      cetech.pim.version="${PIM_VERSION}" \
      cetech.bridge.version="${BRIDGE_VERSION}"
