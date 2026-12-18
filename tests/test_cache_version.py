"""Fails when site files changed but the cache name in sw.js was not bumped,
which would leave saved (offline) copies showing old data.
Run:  python tests/test_cache_version.py"""
import subprocess
import sys

SITE = ["index.html", "catalog.json", "config.json", "img", "pdf"]


def git(*a):
    return subprocess.run(["git", *a], capture_output=True, text=True).stdout.strip()


dirty = git("status", "--porcelain", "--", *SITE)
sw_dirty = git("status", "--porcelain", "--", "sw.js")
last_site = int(git("log", "-1", "--format=%ct", "--", *SITE) or 0)
last_sw = int(git("log", "-1", "--format=%ct", "--", "sw.js") or 0)

if dirty and not sw_dirty:
    sys.exit("Site files changed: bump the cache name in sw.js (const V = ...).")
if not dirty and last_site > last_sw:
    sys.exit("A commit changed site files after sw.js: bump the cache name in sw.js.")
print("cache version ok")
