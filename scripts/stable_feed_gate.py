#!/usr/bin/env python3
"""Decide whether the canonical Panel feed warrants a site build."""
import json
import os
import sys
import re
import urllib.request
from urllib.error import HTTPError

FEED = "https://juanramonvf.github.io/miura-panel/updates/stable.json"
DEPLOYED = "https://miura.srtgateway.ovh/panel-stable.json"


def read(url):
    request = urllib.request.Request(url, headers={"User-Agent": "miura-site-feed-gate/1"})
    with urllib.request.urlopen(request, timeout=15) as response:
        value = json.load(response)
    if not isinstance(value, dict) or not all(isinstance(value.get(k), str) for k in ("version", "installer", "sha256")):
        raise ValueError("invalid stable metadata")
    return value


def decision(current, deployed):
    def version(value):
        if not re.fullmatch(r"\d+\.\d+\.\d+", value):
            raise ValueError("invalid stable version")
        return tuple(map(int, value.split(".")))
    if deployed is None:
        return "changed"
    current_version, deployed_version = version(current["version"]), version(deployed["version"])
    if current_version < deployed_version:
        raise ValueError("stable version regression")
    if current_version == deployed_version:
        if any(current[k] != deployed[k] for k in ("installer", "sha256")):
            raise ValueError("stable metadata conflict for existing version")
        return "unchanged"
    return "changed"


if __name__ == "__main__":
    try:
        current = read(FEED)
        try:
            deployed = read(DEPLOYED)
        except HTTPError as exc:
            if exc.code != 404:
                raise
            deployed = None
        result = decision(current, deployed)
        print(result)
        if os.getenv("GITHUB_OUTPUT"):
            with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as out:
                out.write(f"changed={'true' if result == 'changed' else 'false'}\n")
    except Exception as exc:
        print(f"stable feed gate failed: {exc}", file=sys.stderr)
        raise SystemExit(1)
