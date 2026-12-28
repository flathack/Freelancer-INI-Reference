#!/usr/bin/env python3
"""Lists every section and key name that the decompiled source compares while reading INI files.

usage: engine_keys.py <Freelancer-Decomp folder>   writes generated/engine_keys.json
"""
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CALL = re.compile(r'\b(is_header|is_value|find_header)\s*\(\s*"([^"]+)"')


def main():
    source = Path(sys.argv[1])
    headers, keys = {}, {}
    for path in sorted((source / "src").rglob("*.cpp")):
        for number, line in enumerate(path.read_text("utf-8", "replace").splitlines(), 1):
            for call, name in CALL.findall(line):
                target = headers if call != "is_value" else keys
                target.setdefault(name.lower(), {"name": name, "at": []})["at"].append(
                    f"{path.relative_to(source).as_posix()}#L{number}")
    commit = subprocess.run(["git", "-C", source, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    (ROOT / "generated/engine_keys.json").write_text(
        json.dumps({"commit": commit, "sections": headers, "keys": keys}, indent=1, sort_keys=True) + "\n")
    print(len(headers), "sections,", len(keys), "keys")


main()
