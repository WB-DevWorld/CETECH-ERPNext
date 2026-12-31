#!/usr/bin/env bash
# Builds the practice system the WooCommerce journeys run on: MariaDB, Redis, a bench with the PIM and the
# Bridge, and a real WordPress with WooCommerce behind https. Everything is thrown away by `start.sh --stop`.
# See README.md.
#
#   start.sh <folder of cetech_pim> <folder of cetech_commerce_bridge> <folder with the downloaded plugin zips>
#
# The third folder holds woocommerce.zip and wp-cli.phar (and, when wanted, acf.zip or scf.zip, rankmath.zip, storefront.zip, paystack.zip, product_details.zip),
# fetched beforehand: the plugins from downloads.wordpress.org, WP-CLI from its releases on GitHub. Needs Docker and about 10 GB of disk.
set -euo pipefail

NET=woo
SITE=woo.localhost
SHOP_HOST=shop.woo.test
ERP_HOST=erp.woo.test
BENCH_IMAGE=${BENCH_IMAGE:-frappe/erpnext:v16.60.0}
WORK=${WORK:-/tmp/woo-journeys}
HERE=$(cd "$(dirname "$0")" && pwd)

stop() {
  docker rm -f woo-bench woo-db woo-redis woo-shop > /dev/null 2>&1 || true
  docker network rm "$NET" > /dev/null 2>&1 || true
  rm -rf "$WORK"
}
if [ "${1:-}" = "--stop" ]; then stop; exit 0; fi
[ $# = 3 ] || { sed -n '2,10p' "$0"; exit 2; }
PIM=$(realpath "$1") BRIDGE=$(realpath "$2") ZIPS=$(realpath "$3")
for need in woocommerce.zip wp-cli.phar; do [ -f "$ZIPS/$need" ] || { echo "No $need in $ZIPS"; exit 2; }; done
stop
mkdir -p "$WORK/tls"

say() { printf '\n== %s\n' "$*"; }
in_bench() { docker exec -w /home/frappe/frappe-bench woo-bench bash -c "$1"; }
wp() { docker exec -u www-data -w /var/www/html woo-shop php -d memory_limit=1G /usr/local/bin/wp-cli.phar "$@"; }

say "A certificate authority of this machine alone, and the shop's certificate"
(
  cd "$WORK/tls"
  # Python checks certificates strictly: the authority must say what its key is for, and the shop's must name it.
  openssl req -x509 -newkey rsa:2048 -nodes -days 30 -subj "/CN=Woo practice CA" -keyout ca.key -out ca.crt \
    -addext "basicConstraints=critical,CA:TRUE" -addext "keyUsage=critical,keyCertSign,cRLSign" 2> /dev/null
  openssl req -newkey rsa:2048 -nodes -subj "/CN=$SHOP_HOST" -keyout shop.key -out shop.csr 2> /dev/null
  printf 'subjectAltName=DNS:%s,DNS:%s\nbasicConstraints=CA:FALSE\nkeyUsage=critical,digitalSignature,keyEncipherment\nextendedKeyUsage=serverAuth\nsubjectKeyIdentifier=hash\nauthorityKeyIdentifier=keyid\n' "$SHOP_HOST" "$ERP_HOST" > ext.cnf
  openssl x509 -req -in shop.csr -CA ca.crt -CAkey ca.key -CAcreateserial -days 30 -extfile ext.cnf -out shop.crt 2> /dev/null
  chmod 644 shop.key
)
cat > "$WORK/ssl.conf" <<CONF
<VirtualHost *:443>
  ServerName $SHOP_HOST
  DocumentRoot /var/www/html
  SSLEngine on
  SSLCertificateFile /tls/shop.crt
  SSLCertificateKeyFile /tls/shop.key
  <Directory /var/www/html>
    AllowOverride All
    Require all granted
  </Directory>
</VirtualHost>
<VirtualHost *:443>
  ServerName $ERP_HOST
  SSLEngine on
  SSLCertificateFile /tls/shop.crt
  SSLCertificateKeyFile /tls/shop.key
  ProxyPreserveHost On
  RequestHeader set X-Forwarded-Proto "https"
  RequestHeader set X-Frappe-Site-Name "$SITE"
  ProxyPass / http://woo-bench:8000/
  ProxyPassReverse / http://woo-bench:8000/
</VirtualHost>
CONF

say "Databases, the bench and the shop's web server"
docker network create "$NET" > /dev/null
docker run -d --name woo-db --network "$NET" -e MARIADB_ROOT_PASSWORD=root mariadb:11.8 \
  --character-set-server=utf8mb4 --collation-server=utf8mb4_unicode_ci --skip-character-set-client-handshake > /dev/null
docker run -d --name woo-redis --network "$NET" redis:8.6-alpine > /dev/null
docker run -d --name woo-bench --network "$NET" --entrypoint sleep -v "$HERE/../..:/suite:ro" -v "$WORK/tls:/tls:ro" \
  -e REQUESTS_CA_BUNDLE=/tmp/trusted.crt \
  -v "$PIM:/home/frappe/frappe-bench/apps/cetech_pim" \
  -v "$BRIDGE:/home/frappe/frappe-bench/apps/cetech_commerce_bridge" "$BENCH_IMAGE" infinity > /dev/null
for _ in $(seq 1 60); do
  docker exec woo-db healthcheck.sh --connect --innodb_initialized > /dev/null 2>&1 && break
  sleep 2
done
docker exec woo-db mariadb -uroot -proot -e "CREATE DATABASE IF NOT EXISTS shop CHARACTER SET utf8mb4"
docker run -d --name woo-shop --network "$NET" --network-alias "$SHOP_HOST" --network-alias "$ERP_HOST" \
  -e WORDPRESS_DB_HOST=woo-db -e WORDPRESS_DB_USER=root -e WORDPRESS_DB_PASSWORD=root -e WORDPRESS_DB_NAME=shop \
  -v "$WORK/tls:/tls:ro" -v "$WORK/ssl.conf:/etc/apache2/sites-enabled/ssl.conf:ro" -v "$ZIPS:/zips:ro" \
  -v "$ZIPS/wp-cli.phar:/usr/local/bin/wp-cli.phar:ro" -v "$HERE/practice-only.php:/practice-only.php:ro" \
  wordpress:php8.3-apache sh -c "a2enmod -q ssl proxy proxy_http headers > /dev/null && exec docker-entrypoint.sh apache2-foreground" > /dev/null

say "ERPNext with the PIM and the Bridge"
in_bench "
  set -e
  cat \$(env/bin/python -c 'import certifi; print(certifi.where())') /tls/ca.crt > /tmp/trusted.crt
  ln -sfn /home/frappe/frappe-bench/assets sites/assets
  bench set-config -g db_host woo-db
  for kind in cache queue socketio; do bench set-config -g redis_\$kind redis://woo-redis:6379; done
  packages=\$(ls -d env/lib/python3*/site-packages)
  for app in cetech_pim cetech_commerce_bridge; do
    echo /home/frappe/frappe-bench/apps/\$app > \$packages/\$app.pth
    grep -qx \$app sites/apps.txt || printf '\n%s\n' \$app >> sites/apps.txt
  done
  sed -i '/^\$/d' sites/apps.txt
  bench new-site $SITE --db-root-password root --admin-password admin --mariadb-user-host-login-scope=%
  for app in erpnext cetech_pim cetech_commerce_bridge; do bench --site $SITE install-app \$app; done
  bench --site $SITE set-config allow_tests true
  bench --site $SITE set-config host_name https://$ERP_HOST
" > "$WORK/bench.log" 2>&1 || { tail -30 "$WORK/bench.log"; exit 1; }

say "WordPress and WooCommerce"
for _ in $(seq 1 60); do docker exec woo-shop test -f /var/www/html/wp-includes/version.php && break; sleep 2; done
{
  wp core install --url="https://$SHOP_HOST" --title="Practice shop" --admin_user=shopadmin \
    --admin_password=practice-only-0001 --admin_email=shopadmin@example.test --skip-email
  docker exec woo-shop sh -c "mkdir -p /var/www/html/wp-content/mu-plugins && cp /practice-only.php /var/www/html/wp-content/mu-plugins/ && chown -R www-data:www-data /var/www/html/wp-content/mu-plugins"
  # The store app's helpers for shops that take cards through Paystack's plugin, and for new products from
  # ERPNext; an older store app has none.
  for helper in cetech-one-payment-at-a-time.php cetech-new-arrivals.php; do
    [ -f "$BRIDGE/shop_helpers/$helper" ] || continue
    docker cp "$BRIDGE/shop_helpers/$helper" woo-shop:/var/www/html/wp-content/mu-plugins/
    docker exec woo-shop chown www-data:www-data "/var/www/html/wp-content/mu-plugins/$helper"
  done
  wp rewrite structure '/%postname%/' --hard
  wp plugin install /zips/woocommerce.zip --activate
  for extra in acf scf rankmath paystack product_details; do [ -f "$ZIPS/$extra.zip" ] && wp plugin install "/zips/$extra.zip" --activate; done
  [ -f "$ZIPS/storefront.zip" ] && wp theme install /zips/storefront.zip --activate
  wp option update woocommerce_currency GHS
  wp option update woocommerce_default_country GH:AA
  wp option update woocommerce_store_address "1 Practice Street"
  wp option update woocommerce_store_city Accra
  wp option update woocommerce_prices_include_tax yes
  wp option update woocommerce_calc_taxes no
  wp option update woocommerce_manage_stock yes
  wp option update woocommerce_enable_guest_checkout yes
  wp option update woocommerce_coming_soon no
  wp option update woocommerce_cod_settings '{"enabled":"yes","title":"Cash on delivery","description":"Pay when the goods arrive.","instructions":"Pay when the goods arrive."}' --format=json
  wp wc tool run install_pages --user=shopadmin
} > "$WORK/shop.log" 2>&1 || { tail -30 "$WORK/shop.log"; exit 1; }

say "The shop's key, made for Read and Write, kept on this machine only"
docker exec -u www-data -w /var/www/html woo-shop php -d memory_limit=1G /usr/local/bin/wp-cli.phar eval '
  global $wpdb;
  $key = "ck_" . wc_rand_hash(); $secret = "cs_" . wc_rand_hash();
  $wpdb->insert($wpdb->prefix . "woocommerce_api_keys", array(
    "user_id" => 1, "description" => "Practice bridge", "permissions" => "read_write",
    "consumer_key" => wc_api_hash($key), "consumer_secret" => $secret, "truncated_key" => substr($key, -7)));
  echo json_encode(array("key" => $key, "secret" => $secret));' > "$WORK/key.json"
docker cp -q "$WORK/key.json" woo-bench:/tmp/woo-key.json

say "Companies, tax and goods"
in_bench "cd sites && ../env/bin/python -W ignore /suite/sites/woo_journeys/prepare.py $SITE --this-is-a-test-site"
docker exec -d -w /home/frappe/frappe-bench/sites woo-bench \
  ../env/bin/gunicorn -b 0.0.0.0:8000 -w 3 -t 120 -p /tmp/woo-web.pid "frappe.app:application_with_statics()"

say "Ready. Run the journeys with:"
echo "docker exec -w /home/frappe/frappe-bench/sites woo-bench ../env/bin/python -W ignore /suite/sites/woo_journeys/journeys.py $SITE"
