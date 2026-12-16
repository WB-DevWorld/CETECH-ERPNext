#!/usr/bin/env bash
# Run once on the staging server, before the first deploy: the private network and the
# shared sites volume that the three staging services use. Safe to run again.
set -euo pipefail
docker network inspect cetech-erpnext-staging >/dev/null 2>&1 \
  || docker network create --driver bridge --internal=false cetech-erpnext-staging
docker volume inspect cetech-erpnext-staging-sites >/dev/null 2>&1 \
  || docker volume create cetech-erpnext-staging-sites
echo "Staging network and sites volume are ready."
