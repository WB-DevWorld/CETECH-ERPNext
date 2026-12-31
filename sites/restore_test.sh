#!/bin/bash
# The restore test of restore_test.py on a throwaway bench: a database, a cache and one bench container on a
# network of their own that has no way out, all removed at the end. How and when: docs/runbooks/RESTORE_TEST.md.
#
#   IMAGE=<suite image by digest> restore_test.sh <folder with the copy>
#   IMAGE=<suite image by digest> SETTINGS=<root-only file> restore_test.sh bucket [stamp]
#
#   SETTINGS   for the bucket: a file only its owner can read, with the RESTORE_S3_... lines of restore_test.py.
#              Used by one container that only lists and downloads, before the test. Remove it afterwards.
#   RECORD     for the bucket: the <stamp>-...-record.json of that copy, when it is not in the bucket itself
#   WORK       where the results are written (/root/restore-tests)
#
# IMAGE is the image the copy was made with, or a newer one. Not to be run on a server that sells: use the
# staging server or a rented one, with free space of four times the size of the copy.
set -uo pipefail

IMAGE="${IMAGE:?the suite image, by digest}"
SOURCE="${1:?a folder with the copy, or the word bucket}"
WORK="${WORK:-/root/restore-tests}"
HERE="$(cd "$(dirname "$0")" && pwd)"
P=restoretest
BENCH=/home/frappe/frappe-bench
umask 077
mkdir -p "$WORK"
DB_ROOT_PASSWORD="$(openssl rand -hex 16)"
export DB_ROOT_PASSWORD
FETCHED=""

cleanup() {
	docker rm -fv $P-bench $P-fetch $P-db $P-redis >/dev/null 2>&1
	docker volume rm $P-sites >/dev/null 2>&1
	docker network rm $P-net >/dev/null 2>&1
	[ -z "$FETCHED" ] || rm -rf "$FETCHED"
	echo "== left behind: $(docker ps -a --format '{{.Names}}' | grep -c "^$P-") containers, $(docker volume ls --format '{{.Name}}' | grep -c "^$P-") volumes, $(docker network ls --format '{{.Name}}' | grep -c "^$P-") networks"
}
if docker ps -a --format '{{.Names}}' | grep -q "^$P-"; then
	echo "FAILED: containers named $P-... exist. Another test is running, or one was cut off: look, then remove them."
	exit 1
fi
trap cleanup EXIT

if [ "$SOURCE" = "bucket" ]; then
	[ -r "${SETTINGS:-}" ] || { echo "FAILED: SETTINGS is not set or cannot be read"; exit 1; }
	FETCHED="$(mktemp -d "$WORK/fetched-XXXXXX")"
	echo "== fetch from the bucket"
	START=$(date +%s)
	docker run --rm --name $P-fetch --user 0 --env-file "$SETTINGS" \
		-v "$HERE":/scripts:ro -v "$FETCHED":/copy -w $BENCH/sites --entrypoint bash "$IMAGE" -c \
		'[ -f apps.txt ] || touch apps.txt; ../env/bin/python -W ignore /scripts/restore_test.py fetch /copy '"${2:+--stamp $2}" || exit 1
	[ -z "${RECORD:-}" ] || cp "$RECORD" "$FETCHED/" || exit 1
	echo "fetched in $(($(date +%s) - START)) seconds"
	SOURCE="$FETCHED"
fi
SOURCE="$(cd "$SOURCE" && pwd)" || exit 1

docker network create --internal $P-net >/dev/null || exit 1
docker volume create $P-sites >/dev/null
docker run -d --name $P-db --network $P-net -e MARIADB_ROOT_PASSWORD="$DB_ROOT_PASSWORD" mariadb:11.8 \
	--character-set-server=utf8mb4 --collation-server=utf8mb4_unicode_ci --skip-character-set-client-handshake \
	--max-allowed-packet=512M >/dev/null
docker run -d --name $P-redis --network $P-net redis:8.6-alpine >/dev/null
for _ in $(seq 1 60); do
	docker exec $P-db healthcheck.sh --connect --innodb_initialized >/dev/null 2>&1 && break
	sleep 2
done
# Started as root only to hand the read-only copy and the results over; everything of Frappe runs as frappe.
docker run --name $P-bench --network $P-net --user 0 -e DB_ROOT_PASSWORD \
	-v $P-sites:$BENCH/sites -v "$HERE":/scripts:ro -v "$SOURCE":/copy:ro --entrypoint bash "$IMAGE" -c '
set -uo pipefail
cd '$BENCH'
cp -r /copy /tmp/copy && chown -R frappe /tmp/copy && install -d -o frappe -m 700 /tmp/results && chown frappe sites || exit 1
exec setpriv --reuid frappe --regid "$(id -g frappe)" --init-groups env HOME=/home/frappe bash -c "
	[ -e sites/assets ] || ln -s ../assets sites/assets
	ls -1 apps > sites/apps.txt
	[ -f sites/common_site_config.json ] || echo {} > sites/common_site_config.json
	bench set-config -g db_host '$P'-db && bench set-config -gp db_port 3306 || exit 1
	for r in redis_cache redis_queue redis_socketio; do bench set-config -g \$r redis://'$P'-redis:6379; done
	cd sites && ../env/bin/python -W ignore /scripts/restore_test.py run /tmp/copy --out /tmp/results
"'
RC=$?
docker cp $P-bench:/tmp/results/. "$WORK/" >/dev/null 2>&1 && echo "== results in $WORK (private)"
exit $RC
