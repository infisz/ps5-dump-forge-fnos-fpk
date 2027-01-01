#!/usr/bin/env python3
import hashlib
import json
import os
import shutil
import subprocess
import sys
import urllib.request

D_RAW = "https://githubusercontent.com"
REPO = "Macondo1224/ps5-dump-forge-fpk-build"
MANIFEST_URL = "https://raw." + "githubusercontent.com/Macondo1224/ps5-dump-forge-fpk-build/main/feed/manifest.json"
APP_BIN = "/var/apps/ps5dumpforge/target/bin/ps5-dump-forge-webui"

def fetch_manifest():
    req = urllib.request.Request(MANIFEST_URL, headers={"User-Agent": "fnos-updater/1.0"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))

def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()

def update():
    data = fetch_manifest()
    asset = data["assets"]["x86_64"]
    url = asset["file"]
    expected_sha = asset["sha256"]

    tmp_bin = APP_BIN + ".new"
    urllib.request.urlretrieve(url, tmp_bin)

    if sha256_file(tmp_bin) != expected_sha:
        os.remove(tmp_bin)
        print("SHA256 mismatch", file=sys.stderr)
        sys.exit(1)

    os.chmod(tmp_bin, 0o755)
    subprocess.run([tmp_bin, "--version"], check=True)
    shutil.move(tmp_bin, APP_BIN)
    subprocess.run(["/var/apps/ps5dumpforge/cmd/main", "stop"], check=False)
    subprocess.run(["/var/apps/ps5dumpforge/cmd/main", "start"], check=True)
    print(f"Updated to {data.get('version')}")

if __name__ == "__main__":
    update()
