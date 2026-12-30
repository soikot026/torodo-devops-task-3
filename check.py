#!/usr/bin/env python3
"""Check 10 baseline items on api-01, api-02, web-01 snapshots."""
import json, os, sys
BASE = sys.argv[1] if len(sys.argv) > 1 else "snapshots"
SERVERS = ["api-01", "api-02", "web-01"]
def read(s, f):
    p = os.path.join(BASE, s, f)
    return open(p).read() if os.path.exists(p) else ""
def sshd(s, key):
    for line in read(s, "sshd_config").splitlines():
        parts = line.split()
        if len(parts) == 2 and parts[0] == key:
            return parts[1]  # sshd uses first value
    return None
def pkg(s, name):
    for line in read(s, "packages.txt").splitlines():
        p = line.split()
        if p and p[0] == name:
            return p[1]
    return None
CHECKS = [
    ("timezone Etc/UTC", lambda s: json.loads(read(s, "facts.json"))["timezone"] == "Etc/UTC"),
    ("PermitRootLogin no", lambda s: sshd(s, "PermitRootLogin") == "no"),
    ("PasswordAuthentication no", lambda s: sshd(s, "PasswordAuthentication") == "no"),
    ("X11Forwarding no", lambda s: sshd(s, "X11Forwarding") == "no"),
    ("MaxAuthTries 3", lambda s: sshd(s, "MaxAuthTries") == "3"),
    ("AllowTcpForwarding no", lambda s: sshd(s, "AllowTcpForwarding") == "no"),
    ("openssl version", lambda s: pkg(s, "openssl") == "3.0.2-0ubuntu1.19"),
    ("no telnetd/rsh-server", lambda s: pkg(s, "telnetd") is None and pkg(s, "rsh-server") is None),
    ("ssh+cron+chrony running", lambda s: all(f"{x} running" in read(s, "services.txt") for x in ["ssh", "cron", "chrony"])),
    ("no sanjib account", lambda s: "sanjib:" not in read(s, "users.txt")),
]
for s in SERVERS:
    print(f"== {s}")
    for name, fn in CHECKS:
        print(f"{'OK       ' if fn(s) else 'DIFFERENT'} {name}")
