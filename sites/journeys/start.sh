#!/usr/bin/env bash
# Builds the practice system the journeys run on: MariaDB, Redis, a bench with the PIM and the Bridge, and
# CETECH Medusa from its own code. Everything is thrown away by `start.sh --stop`. See README.md.
#
#   start.sh <folder of cetech_pim> <folder of cetech_commerce_bridge> <folder of cetech_medusa>
#
# Needs Docker, Node and pnpm, about 6 GB of disk and free ports 5432, 9000, 9911, 9922 and 9933.
set -euo pipefail

NET=journeys
SITE=journeys.localhost
BENCH_IMAGE=${BENCH_IMAGE:-frappe/erpnext:v16.60.0}
WORK=${WORK:-/tmp/journeys}
HERE=$(cd "$(dirname "$0")" && pwd)

stop() {
  for name in medusa pretend; do
    # Each was started in a session of its own, so its number stands for everything it started.
    if [ -f "$WORK/$name.pid" ]; then kill -- "-$(cat "$WORK/$name.pid")" 2> /dev/null || true; fi
  done
  docker rm -f journeys-bench journeys-db journeys-redis journeys-pg > /dev/null 2>&1 || true
  docker network rm "$NET" > /dev/null 2>&1 || true
  rm -rf "$WORK"
}
if [ "${1:-}" = "--stop" ]; then stop; exit 0; fi
[ $# = 3 ] || { sed -n '2,8p' "$0"; exit 2; }
PIM=$(realpath "$1") BRIDGE=$(realpath "$2") MEDUSA=$(realpath "$3")
stop
mkdir -p "$WORK"

say() { printf '\n== %s\n' "$*"; }
in_bench() { docker exec -w /home/frappe/frappe-bench journeys-bench bash -c "$1"; }

say "Databases"
docker network create "$NET" > /dev/null
GATEWAY=$(docker network inspect "$NET" --format '{{(index .IPAM.Config 0).Gateway}}')
docker run -d --name journeys-db --network "$NET" -e MARIADB_ROOT_PASSWORD=root mariadb:11.8 \
  --character-set-server=utf8mb4 --collation-server=utf8mb4_unicode_ci --skip-character-set-client-handshake > /dev/null
docker run -d --name journeys-redis --network "$NET" -p 127.0.0.1:6379:6379 redis:8.6-alpine > /dev/null
docker run -d --name journeys-pg --network "$NET" -p 127.0.0.1:5432:5432 -e POSTGRES_USER=medusa \
  -e POSTGRES_PASSWORD=test-only-medusa-password-000001 -e POSTGRES_DB=matlao_commerce postgres:17-alpine > /dev/null
docker run -d --name journeys-bench --network "$NET" --entrypoint sleep -v "$HERE/../..:/suite:ro" \
  -v "$PIM:/home/frappe/frappe-bench/apps/cetech_pim" \
  -v "$BRIDGE:/home/frappe/frappe-bench/apps/cetech_commerce_bridge" "$BENCH_IMAGE" infinity > /dev/null
for _ in $(seq 1 60); do
  docker exec journeys-db healthcheck.sh --connect --innodb_initialized > /dev/null 2>&1 && break
  sleep 2
done

say "CETECH Medusa"
# The values its own test workflow uses. None opens anything outside this machine.
cat > "$WORK/medusa.env" <<'ENV'
export DATABASE_URL=postgres://medusa:test-only-medusa-password-000001@127.0.0.1:5432/matlao_commerce
export REDIS_URL=redis://127.0.0.1:6379 NODE_ENV=development MEDUSA_DISABLE_TELEMETRY=true
export JWT_SECRET=test-only-jwt-secret-0000000000000001 COOKIE_SECRET=test-only-cookie-secret-00000000001
export STORE_CORS=http://localhost:3000 ADMIN_CORS=http://localhost:9000 AUTH_CORS=http://localhost:3000,http://localhost:9000
export MEDUSA_ALLOW_MANUAL_PAYMENT=true PAYSTACK_SECRET_KEY=sk_test_ci_never_charges
export PAYSTACK_CALLBACK_URL=http://localhost:3000/shop/return/ PAYSTACK_CETECH_CALLBACK_URL=http://localhost:3000/intl/payment/return
export BRIDGE_WEBHOOK_URL=http://localhost:9911/hook BRIDGE_WEBHOOK_SECRET=test-only-bridge-webhook-secret-0000000001
export MATLAO_PLANS_SECRET=test-only-matlao-plans-secret-0000000001
export MATLAO_PLANS_RETURN_URL=http://localhost:3000/api/billing/medusa/return MATLAO_PLANS_WEBHOOK_URL=http://localhost:9911/plans
export MOMO_ACCOUNT_NAME="CI Test Shop" MOMO_ACCOUNT_NUMBER=0200000000
ENV
# shellcheck disable=SC1091
. "$WORK/medusa.env"
cd "$MEDUSA"
script() { pnpm exec medusa exec "./src/scripts/$1.ts"; }
{
  pnpm install --frozen-lockfile
  pnpm migrate
  pnpm seed
  pnpm exec medusa user -e ci@example.test -p ci-only-password-0001
  COMPANY_CODE=cb CHANNEL="CETECH Next.js shop" ACTION=only script channel-company
  COMPANY_CODE=bpa COMPANY_NAME="BPA CETECH GLOBAL LTD" COMPANY_WAREHOUSE="Stores - BPA" COMPANY_COST_CENTER="Main - BPA" script add-company
  COMPANY_CODE=bpa script matlao-plans
  COMPANY_CODE=cetech CHANNEL="Matlao shop" ACTION=add script channel-company
  LOCATION_COMPANY=cetech ERPNEXT_COMPANY="CETECH Ghana" ERPNEXT_WAREHOUSE="Stores - CETECH" ERPNEXT_COST_CENTER="Main - CETECH" \
    CONFIRMED=yes script set-location-erpnext
} > "$WORK/medusa-setup.log" 2>&1 || { tail -30 "$WORK/medusa-setup.log"; exit 1; }
script bridge-access > "$WORK/bridge-access.log"
shop_key() { docker exec journeys-pg psql -U medusa -d matlao_commerce -Atc "select token from api_key where title = '$1' and deleted_at is null limit 1"; }
python3 - "$(sed -n 's/^BRIDGE_SECRET_KEY=//p' "$WORK/bridge-access.log")" "$(shop_key 'Matlao API')" "$(shop_key 'CETECH Next.js API')" "$GATEWAY" > "$WORK/journeys.json" <<'PY'
import json, sys
bridge, matlao, cetech, gateway = sys.argv[1:]
assert bridge and matlao and cetech, "a key is missing: see medusa-setup.log"
print(json.dumps({"bridge": bridge, "matlao": matlao, "cetech": cetech, "gateway": gateway}))
PY
rm "$WORK/bridge-access.log"
# Customers sign in at Medusa with a note signed by their shop's server; the journeys sign as that shop.
rm -f "$WORK/shop-key.pem"
echo "export SHOP_SIGN_IN_KEYS='$(node scripts/smoke-sign-in.mjs keys journeys-shop "$WORK/shop-key.pem")'" >> "$WORK/medusa.env"
# shellcheck disable=SC1091
. "$WORK/medusa.env"
setsid nohup python3 "$HERE/pretend.py" "$GATEWAY" > "$WORK/pretend.log" 2>&1 &
echo $! > "$WORK/pretend.pid"
NODE_OPTIONS="--require $MEDUSA/scripts/fake-paystack.cjs" setsid nohup pnpm dev > "$WORK/medusa.log" 2>&1 &
echo $! > "$WORK/medusa.pid"

say "ERPNext with the PIM and the Bridge"
in_bench "
  set -e
  ln -sfn /home/frappe/frappe-bench/assets sites/assets
  bench set-config -g db_host journeys-db
  for kind in cache queue socketio; do bench set-config -g redis_\$kind redis://journeys-redis:6379; done
  packages=\$(ls -d env/lib/python3*/site-packages)
  for app in cetech_pim cetech_commerce_bridge; do
    echo /home/frappe/frappe-bench/apps/\$app > \$packages/\$app.pth
    grep -qx \$app sites/apps.txt || printf '\n%s\n' \$app >> sites/apps.txt
  done
  sed -i '/^\$/d' sites/apps.txt
  bench new-site $SITE --db-root-password root --admin-password admin --mariadb-user-host-login-scope=%
  for app in erpnext cetech_pim cetech_commerce_bridge; do bench --site $SITE install-app \$app; done
  bench --site $SITE set-config allow_tests true
" > "$WORK/bench.log" 2>&1 || { tail -30 "$WORK/bench.log"; exit 1; }
docker cp -q "$WORK/journeys.json" journeys-bench:/tmp/journeys.json
docker exec -i journeys-bench sh -c 'cat > /tmp/shop-key.pem' < "$WORK/shop-key.pem"
docker exec -d journeys-bench python3 /suite/sites/journeys/store_line.py "$GATEWAY"

say "Waiting for Medusa"
for _ in $(seq 1 90); do curl -sf http://localhost:9000/health > /dev/null && break; sleep 2; done
curl -sf http://localhost:9000/health > /dev/null || { tail -30 "$WORK/medusa.log"; exit 1; }

say "Companies, tax, till and goods"
in_bench "cd sites && ../env/bin/python -W ignore /suite/sites/journeys/prepare.py $SITE --this-is-a-test-site"
docker exec -d -w /home/frappe/frappe-bench/sites journeys-bench \
  ../env/bin/gunicorn -b 0.0.0.0:8000 -w 3 -t 60 -p /tmp/journeys-web.pid "frappe.app:application_with_statics()"

say "Ready. Run the journeys with:"
echo "docker exec -w /home/frappe/frappe-bench/sites journeys-bench ../env/bin/python -W ignore /suite/sites/journeys/journeys.py $SITE"
