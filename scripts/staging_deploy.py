#!/usr/bin/env python3
"""Deploy a suite image to staging through the Dokploy API, update the site, then check it.

Reads DOKPLOY_STAGING_URL and DOKPLOY_STAGING_TOKEN (GitHub secrets; the token only sees the
staging project) and the image from release/manifests/candidate.json, or IMAGE if set.

Steps, stopping at the first failure:
  1. put the image into the workers, application and insights services and deploy them in order
  2. run the staging schedule "Staging update: migrate the site" (a Deploy alone does not migrate)
  3. read-only checks on the staging site: ping answers "pong", the sign-in page answers 200

Host names come from Dokploy at run time and are masked in the log; nothing real is written here.
"""
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request

BASE = os.environ["DOKPLOY_STAGING_URL"].rstrip("/") + "/api/"
TOKEN = os.environ["DOKPLOY_STAGING_TOKEN"]
IMAGE_SERVICES = ["workers", "application", "insights"]
MIGRATE_SCHEDULE = "Staging update: migrate the site"
WAIT_SECONDS = 20 * 60
# A failed service deploy is tried again after a pause before the run gives up. Note: the
# "manifest unknown / No such image" failures of 17 Dec 2026 were not registry lag but Dokploy's
# ghcr login on the staging host lacking read:packages (403 read_package); retries do not fix
# that, the Dokploy registry token does. Retries stay for short-lived Dokploy or registry errors.
DEPLOY_ATTEMPTS = 3
RETRY_PAUSE_SECONDS = 5 * 60


def mask(value):
    if value and os.environ.get("GITHUB_ACTIONS"):
        print(f"::add-mask::{value}")


mask(os.environ["DOKPLOY_STAGING_URL"].split("//")[-1])


def call(path, data=None):
    req = urllib.request.Request(
        BASE + path,
        data=json.dumps(data).encode() if data is not None else None,
        headers={"x-api-key": TOKEN, "content-type": "application/json", "accept": "application/json"},
        method="POST" if data is not None else "GET",
    )
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            body = resp.read()
            return json.loads(body) if body else None
    except urllib.error.HTTPError as err:
        sys.exit(f"Dokploy refused {path.split('?')[0]}: HTTP {err.code}")


def latest(deployments):
    return max(deployments, key=lambda d: d.get("createdAt", "")) if deployments else None


def wait_for(list_path, before_id, what):
    """Wait for the next deployment after before_id; True when it is done, False when it failed."""
    deadline = time.time() + WAIT_SECONDS
    while time.time() < deadline:
        newest = latest(call(list_path) or [])
        if newest and newest.get("deploymentId") != before_id and newest.get("status") in ("done", "error"):
            return newest["status"] == "done"
        time.sleep(10)
    sys.exit(f"{what}: still running after {WAIT_SECONDS // 60} minutes")


def deploy(cid, what):
    list_path = f"deployment.allByCompose?composeId={cid}"
    for attempt in range(1, DEPLOY_ATTEMPTS + 1):
        before = latest(call(list_path) or [])
        call("compose.deploy", {"composeId": cid, "title": "Staging deploy from the release manifest"})
        if wait_for(list_path, before and before["deploymentId"], what):
            return
        if attempt < DEPLOY_ATTEMPTS:
            print(f"{what}: failed in Dokploy, trying again in {RETRY_PAUSE_SECONDS // 60} minutes")
            time.sleep(RETRY_PAUSE_SECONDS)
    sys.exit(f"{what}: failed in Dokploy {DEPLOY_ATTEMPTS} times (see its deployment log)")


def image_from_manifest():
    if os.environ.get("IMAGE"):
        return os.environ["IMAGE"]
    with open("release/manifests/candidate.json", encoding="utf-8") as fh:
        return json.load(fh)["image"]


def main():
    image = image_from_manifest()
    if not re.fullmatch(r"ghcr\.io/[a-z0-9-]+/[a-z0-9-]+@sha256:[0-9a-f]{64}", image):
        sys.exit("The manifest image is not a pinned ghcr.io digest")
    print(f"Image: {image}")

    projects = call("project.all")
    env = next(e for p in projects for e in p["environments"] if e["name"] == "staging")
    services = {c["name"]: c for c in env.get("compose", [])}

    for name in IMAGE_SERVICES:
        if name not in services:
            print(f"- {name}: not set up on staging, skipped")
            continue
        cid = services[name]["composeId"]
        current = call(f"compose.one?composeId={cid}")
        env_text = current.get("env") or ""
        if name == "insights" and not re.search(r"(?m)^INSIGHTS_DB_ROOT_PASSWORD=\S", env_text):
            print("- insights: not finished setting up on staging, skipped")
            continue
        new_env = re.sub(r"(?m)^FRAPPE_SUITE_IMAGE=.*$", f"FRAPPE_SUITE_IMAGE={image}", env_text)
        if "FRAPPE_SUITE_IMAGE=" not in new_env:
            sys.exit(f"{name}: no FRAPPE_SUITE_IMAGE line in its Dokploy environment")
        if new_env != env_text:
            call("compose.update", {"composeId": cid, "env": new_env})
        deploy(cid, f"Deploy {name}")
        print(f"- {name}: deployed")

    app_id = services["application"]["composeId"]
    schedules = {s["name"]: s for s in call(f"schedule.list?id={app_id}&scheduleType=compose") or []}
    if MIGRATE_SCHEDULE not in schedules:
        sys.exit(f'Staging has no schedule named "{MIGRATE_SCHEDULE}"')
    sid = schedules[MIGRATE_SCHEDULE]["scheduleId"]
    before = latest(call(f"deployment.allByType?id={sid}&type=schedule") or [])
    call("schedule.runManually", {"scheduleId": sid})
    if not wait_for(f"deployment.allByType?id={sid}&type=schedule", before and before["deploymentId"], "Site update (migrate)"):
        sys.exit("Site update (migrate): failed in Dokploy (see its deployment log)")
    print("- site updated (migrate)")

    hosts = [d["host"] for d in call(f"domain.byComposeId?composeId={app_id}") or []]
    if not hosts:
        sys.exit("The application service has no domain in Dokploy")
    host = hosts[0]
    mask(host)
    for path, check in (("/api/method/ping", lambda b: b'"pong"' in b), ("/login", lambda b: True)):
        try:
            with urllib.request.urlopen(f"https://{host}{path}", timeout=60) as resp:
                ok = resp.status == 200 and check(resp.read())
        except urllib.error.URLError:
            ok = False
        if not ok:
            sys.exit(f"Check failed: {path}")
        print(f"- check passed: {path}")
    print("Staging is on the manifest image, updated and answering.")


if __name__ == "__main__":
    main()
