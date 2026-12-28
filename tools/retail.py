#!/usr/bin/env python3
"""Counts which keys the original game files use, in which order and with which values.

usage: retail.py <Freelancer folder>   writes generated/retail.json

Only counts, number ranges and a few typical values are kept, never the files themselves.
"""
import collections
import fnmatch
import json
import sys
from pathlib import Path

import freelancer_ini

ROOT = Path(__file__).resolve().parent.parent


def file_type(types, relative):
    """The first file type with a fitting pattern, the ones with more literal text first."""
    path = relative.lower()
    fits = [(len(pattern.replace("*", "")), -index, kind["id"])
            for index, kind in enumerate(types) for pattern in kind["paths"]
            if pattern.count("/") == path.count("/") and fnmatch.fnmatchcase(path, pattern.lower())]
    return max(fits)[2] if fits else None


def order_of(sequences):
    """Names in their usual order: sorted by the mean relative position."""
    places = collections.defaultdict(list)
    for sequence in sequences:
        names = list(dict.fromkeys(sequence))
        for index, name in enumerate(names):
            places[name].append(index / max(1, len(names) - 1) if len(names) > 1 else 0.0)
    return sorted(places, key=lambda name: (sum(places[name]) / len(places[name]), name))


def value_summary(columns):
    result = []
    for column in columns:
        numbers = [v for v in column if not isinstance(v, str)]
        entry = {"count": len(column)}
        if numbers:
            entry["min"], entry["max"] = min(numbers), max(numbers)
        words = collections.Counter(str(v) for v in column)
        entry["distinct"] = len(words)
        entry["common"] = [word for word, _ in words.most_common(12 if len(words) <= 12 else 4)]
        result.append(entry)
    return result


def main():
    game = Path(sys.argv[1])
    types = json.loads((ROOT / "data/filetypes.json").read_text())
    blocks = collections.defaultdict(lambda: collections.defaultdict(list))
    files, unknown, names = collections.Counter(), [], {}
    for path in sorted(p for p in game.rglob("*") if p.suffix.lower() == ".ini"):
        relative = path.relative_to(game).as_posix()
        kind = file_type(types, relative)
        if not kind:
            unknown.append(relative)
            continue
        files[kind] += 1
        for section, entries in freelancer_ini.read(path):
            names.setdefault((kind, section.lower()), collections.Counter())[section] += 1
            blocks[kind][section.lower()].append(entries)
    result = {}
    for kind, sections in blocks.items():
        result[kind] = {"files": files[kind], "sections": {}}
        for section, entries in sections.items():
            keys = {}
            for block in entries:
                counts = collections.Counter(key.lower() for key, _ in block)
                for key, amount in counts.items():
                    entry = keys.setdefault(key, {"names": collections.Counter(), "in": 0, "most": 0, "columns": []})
                    entry["in"] += 1
                    entry["most"] = max(entry["most"], amount)
                for key, values in block:
                    entry = keys[key.lower()]
                    entry["names"][key] += 1
                    for index, value in enumerate(values[:12]):
                        while len(entry["columns"]) <= index:
                            entry["columns"].append([])
                        entry["columns"][index].append(value)
            order = order_of([[key.lower() for key, _ in block] for block in entries])
            result[kind]["sections"][section] = {
                "name": names[(kind, section)].most_common(1)[0][0],
                "blocks": len(entries),
                "keys": {key: {"name": keys[key]["names"].most_common(1)[0][0], "in": keys[key]["in"],
                               "most": keys[key]["most"], "values": value_summary(keys[key]["columns"])}
                         for key in order}}
    (ROOT / "generated/retail.json").write_text(json.dumps(result, indent=1, ensure_ascii=False) + "\n")
    print(f"{sum(files.values())} files, {len(result)} types, without a type: {unknown}")
    print("types without a file:", [t["id"] for t in types if t["id"] not in result])
    print("sections", sum(len(t["sections"]) for t in result.values()),
          "keys", sum(len(s["keys"]) for t in result.values() for s in t["sections"].values()))


main()
