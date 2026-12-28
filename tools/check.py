#!/usr/bin/env python3
"""Checks the data files. usage: check.py [--source <Freelancer-Decomp folder>] [file ids ...]

Errors: broken format, missing translation, keys of the original game that are not described,
wrong places in the source. With no ids everything is checked, including the overall coverage.
"""
import argparse
import json
import re
import sys
from pathlib import Path

import guides

ROOT = Path(__file__).resolve().parent.parent
TYPES = {"text", "int", "float", "bool", "nickname", "path", "enum", "ids", "flag"}
FIELDS = {
    "file": {"id", "title", "summary", "found", "sections"},
    "common": {"id", "title", "keys"},
    "section": {"name", "aliases", "summary", "order", "include", "keys", "example", "status"},
    "key": {"name", "label", "aliases", "summary", "values", "list", "repeat", "required", "notes", "status", "source"},
    "value": {"type", "of", "label", "default", "min", "max", "unit", "options", "optional", "open"},
    "option": {"value", "en", "de"},
}
UMLAUT = re.compile(r"\b(fuer|ueber\w*|koennen|muss?en|moeg\w+|groess\w+|zurueck\w*|waehr\w+|naechst\w*|gueltig\w*|laeuft|schluess\w+|ausruest\w+)\b", re.I)


class Checker:
    def __init__(self, source):
        self.source, self.lines = source, {}
        self.errors, self.where = [], ""

    def error(self, text):
        self.errors.append(f"{self.where}: {text}")

    def fields(self, thing, kind):
        extra = set(thing) - FIELDS[kind]
        if extra:
            self.error(f"unknown fields {sorted(extra)}")

    def text(self, thing, name, needed=True):
        value = thing.get(name)
        if value is None:
            if needed:
                self.error(f"'{name}' is missing")
            return
        if not isinstance(value, dict) or set(value) != {"en", "de"} or not all(isinstance(v, str) and v.strip() for v in value.values()):
            self.error(f"'{name}' needs a text for en and de")
        elif UMLAUT.search(value["de"]):
            self.error(f"'{name}': write umlauts: {UMLAUT.search(value['de']).group()}")

    def place(self, place):
        match = re.fullmatch(r"(src/[\w./ -]+)#L(\d+)", place)
        if not match:
            return self.error(f"source '{place}' is not src/<file>#L<line>")
        if not self.source:
            return
        name, line = match.group(1), int(match.group(2))
        if name not in self.lines:
            path = self.source / name
            self.lines[name] = path.read_text("utf-8", "replace").splitlines() if path.is_file() else []
        if line > len(self.lines[name]) or not self.lines[name][line - 1].strip():
            self.error(f"source '{place}' does not exist or is empty")

    def key(self, key):
        self.fields(key, "key")
        self.text(key, "summary")
        self.text(key, "notes", False)
        self.text(key, "label", key.get("name") == "*")
        if key.get("status") not in (None, "ignored", "unclear"):
            self.error("status is not ignored or unclear")
        if key.get("repeat") not in (None, "append", "last", "first"):
            self.error("repeat is not append, last or first")
        if not key.get("source") and key.get("status") != "ignored":
            self.error("no source")
        for place in key.get("source", []):
            self.place(place)
        values = key.get("values", [])
        for index, value in enumerate(values):
            self.fields(value, "value")
            if value.get("type") not in TYPES:
                self.error(f"value {index}: unknown type {value.get('type')}")
            self.text(value, "label", len(values) > 1)
            if value.get("type") == "enum" and not value.get("options"):
                self.error(f"value {index}: enum without options")
            if value.get("type") == "nickname" and not value.get("of"):
                self.error(f"value {index}: nickname without 'of'")
            if "default" in value and not isinstance(value["default"], str):
                self.error(f"value {index}: default has to be text")
            for option in value.get("options", []):
                self.fields(option, "option")
                if ("en" in option) != ("de" in option):
                    self.error(f"option {option.get('value')} is not in both languages")

    def keys(self, keys, where):
        names = set()
        for key in keys:
            self.where = f"{where} {key.get('name')}"
            self.key(key)
            for name in [key.get("name", "")] + key.get("aliases", []):
                if name.lower() in names:
                    self.error(f"'{name}' is described twice")
                names.add(name.lower())
        return names


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", type=Path)
    parser.add_argument("ids", nargs="*")
    arguments = parser.parse_args()
    check = Checker(arguments.source)
    types = json.loads((ROOT / "data/filetypes.json").read_text())
    retail = json.loads((ROOT / "generated/retail.json").read_text())
    engine = json.loads((ROOT / "generated/engine_keys.json").read_text())

    common, shared, described, places = {}, {}, set(), {}
    for path in sorted((ROOT / "data/common").glob("*.json")):
        check.where = path.name
        data = json.loads(path.read_text())
        check.fields(data, "common")
        check.text(data, "title")
        common[path.stem] = check.keys(data["keys"], f"common/{path.stem}")
        shared[path.stem] = {name.lower(): key for key in data["keys"] for name in [key["name"]] + key.get("aliases", [])}
        if data["id"] != path.stem:
            check.error("id is not the file name")

    count = 0
    for kind in types:
        name = kind["id"]
        if arguments.ids and name not in arguments.ids:
            continue
        path = ROOT / f"data/files/{name}.json"
        check.where = name
        if not path.is_file():
            check.error("no data file")
            continue
        data = json.loads(path.read_text())
        check.fields(data, "file")
        if data.get("id") != name:
            check.error("id is not the file name")
        for field in ("title", "summary", "found"):
            check.text(data, field)
        sections = {}
        for section in data["sections"]:
            where = f"{name} [{section.get('name')}]"
            check.where = where
            check.fields(section, "section")
            check.text(section, "summary")
            check.text(section, "order", False)
            names = check.keys(section.get("keys", []), where)
            own = {}
            for include in section.get("include", []):
                own |= shared.get(include, {})
            own |= {name.lower(): key for key in section.get("keys", []) for name in [key["name"]] + key.get("aliases", [])}
            count += len(section.get("keys", []))
            check.where = where
            for include in section.get("include", []):
                if include not in common:
                    check.error(f"unknown include {include}")
                names |= common.get(include, set())
            for title in [section["name"]] + section.get("aliases", []):
                if title.lower() in sections:
                    check.error("section is described twice")
                sections[title.lower()] = names
            found = [retail.get(name, {}).get("sections", {}).get(title.lower(), {"keys": {}})
                     for title in [section["name"]] + section.get("aliases", [])]
            for key, facts in (item for block in found for item in block["keys"].items()):
                if facts["most"] > 1 and key in own and not own[key].get("repeat") and own[key].get("status") != "ignored":
                    check.error(f"{key}: the game files repeat it up to {facts['most']} times, 'repeat' is missing")
            described |= names
        places[name] = sections
        check.where = name
        for section, facts in retail.get(name, {}).get("sections", {}).items():
            if section not in sections:
                check.error(f"section [{facts['name']}] of the game files is not described")
            elif "*" not in sections[section]:
                missing = [entry["name"] for key, entry in facts["keys"].items() if key not in sections[section]]
                if missing:
                    check.error(f"[{facts['name']}] not described: {', '.join(missing)}")
    if not arguments.ids:
        for names in common.values():
            described |= names
        known = json.loads((ROOT / "data/not-ini.json").read_text())
        check.where = "engine"
        for key, facts in engine["keys"].items():
            if key not in described and key not in known:
                check.error(f"key '{facts['name']}' is read at {facts['at'][0]} but not described")
        articles = guides.check(places, lambda where, text: check.errors.append(f"{where}: {text}"))
        print(f"{articles} help articles checked")
    print("\n".join(check.errors))
    print(f"{count} keys checked, {len(check.errors)} errors")
    return bool(check.errors)


sys.exit(main())
