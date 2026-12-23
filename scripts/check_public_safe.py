#!/usr/bin/env python3
"""This repository is public. Fail if a tracked file holds a real address, host,
share id or anything that looks like a secret. Real values live in Dokploy's
environment and secrets only; files here carry placeholders.

Allowed addresses: loopback, 0.0.0.0, and the documentation ranges
192.0.2.0/24, 198.51.100.0/24, 203.0.113.0/24 (RFC 5737).
"""
import ipaddress
import re
import subprocess
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
files = subprocess.run(["git", "ls-files"], cwd=root, capture_output=True, text=True, check=True).stdout.split()

ALLOWED_NETS = [ipaddress.ip_network(n) for n in (
    "127.0.0.0/8", "0.0.0.0/32", "192.0.2.0/24", "198.51.100.0/24", "203.0.113.0/24")]
IPV4 = re.compile(r"(?<![\w.])(\d{1,3}(?:\.\d{1,3}){3})(?![\w.])")
VERSIONISH = re.compile(r"(?:v|version|==|@|:)\s*$", re.I)
RULES = [
    ("a CETECH host name", re.compile(r"\b[a-z0-9.-]*cetechbpa\.com\b", re.I)),
    ("an old practice host", re.compile(r"\b[a-z0-9.-]*dedyn\.io\b", re.I)),
    ("an NFS share id", re.compile(r"share-[0-9a-f]{8}-[0-9a-f]{4}-", re.I)),
    ("a private key", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("a GitHub token", re.compile(r"\b(ghp|gho|ghs|ghu|github_pat)_[A-Za-z0-9_]{20,}")),
    ("a sign-in to a server", re.compile(r"\b(?:root|ubuntu|debian|admin)@\d{1,3}(?:\.\d{1,3}){3}")),
    ("a private email address", re.compile(r"@(?:gmail|googlemail|yahoo|hotmail|outlook|icloud)\.", re.I)),
    ("a payment provider key", re.compile(r"\b[sp]k_live_[A-Za-z0-9]{20,}")),
    ("a Medusa secret key", re.compile(r"\bsk_[0-9a-f]{64}\b")),
    ("a WooCommerce key", re.compile(r"\bc[ks]_[0-9a-f]{40}\b")),
    ("an AI provider key", re.compile(r"\bsk-(?:ant-|proj-)?[A-Za-z0-9_-]{32,}")),
    ("an AWS key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("an encryption key", re.compile(r"encryption_key\"?\s*[:=]\s*\"?[A-Za-z0-9_\-=]{20,}")),
]
SKIP = {"scripts/check_public_safe.py"}

problems = []
for name in files:
    if name in SKIP:
        continue
    path = root / name
    try:
        text = path.read_text(encoding="utf-8")
    except (UnicodeDecodeError, IsADirectoryError, FileNotFoundError):
        continue
    for lineno, line in enumerate(text.splitlines(), 1):
        for m in IPV4.finditer(line):
            if VERSIONISH.search(line[: m.start()]):
                continue
            try:
                ip = ipaddress.ip_address(m.group(1))
            except ValueError:
                continue
            if not any(ip in net for net in ALLOWED_NETS):
                problems.append(f"{name}:{lineno}: address {ip} (use a placeholder from 192.0.2.0/24)")
        for label, rx in RULES:
            if rx.search(line):
                problems.append(f"{name}:{lineno}: {label}")

if problems:
    print("This repository is public. Move these values into Dokploy and put a placeholder here:", file=sys.stderr)
    print("\n".join(problems), file=sys.stderr)
    sys.exit(1)
print(f"Public-safety check passed: {len(files)} tracked files, no real addresses, hosts or secrets.")
