#!/usr/bin/env python3
"""Prints what is known by counting: the keys of a file type in the original game. usage: worksheet.py <file id> ..."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
retail = json.loads((ROOT / "generated/retail.json").read_text())
engine = json.loads((ROOT / "generated/engine_keys.json").read_text())["keys"]
for name in sys.argv[1:]:
    print(f"# {name}: {retail[name]['files']} files")
    for section in retail[name]["sections"].values():
        print(f"[{section['name']}] x{section['blocks']}")
        for key, facts in section["keys"].items():
            values = []
            for value in facts["values"]:
                span = f"{value['min']}..{value['max']} " if "min" in value and value["min"] != value["max"] else ""
                values.append(span + "/".join(word[:40] for word in value["common"][:12 if value["distinct"] <= 12 else 3])
                              + ("" if value["distinct"] <= 12 else f" ({value['distinct']} different)"))
            repeated = f" up to {facts['most']}x" if facts["most"] > 1 else ""
            read = "" if key in engine else "  !! no literal read in the source"
            print(f"  {facts['name']}  in {facts['in']}{repeated} = {' , '.join(values)}{read}")
