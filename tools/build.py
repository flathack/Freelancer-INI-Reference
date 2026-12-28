#!/usr/bin/env python3
"""Builds everything that is published from the data files. usage: build.py [target folder, default "site"]

reference.json   the whole reference in one file, for programs such as FLAtlas
index.json       version, size and checksum of reference.json
en/ de/          one page per file type and per help article
help/            the help articles as FLAtlas reads them, with their list and checksums
"""
import hashlib
import visual
import html
import json
import re
import shutil
import subprocess
import sys
from datetime import date
from pathlib import Path

import guides

ROOT = Path(__file__).resolve().parent.parent
SOURCE = "https://github.com/FreelancerDecomp/Freelancer-Decomp/blob/"
AREAS = [("universe", "Universe", "Universum"), ("solar", "Space objects", "Objekte im All"), ("ships", "Ships", "Schiffe"),
         ("equipment", "Equipment and trade", "Ausrüstung und Handel"), ("missions", "Factions, NPCs, missions", "Fraktionen, NPCs, Missionen"),
         ("characters", "Characters", "Figuren"), ("fx", "Effects", "Effekte"), ("audio", "Audio", "Audio"),
         ("interface", "Interface", "Oberfläche"), ("scripts", "Scripts", "Skripte"), ("root", "Basics", "Grundlagen"),
         ("saves", "Saves and settings", "Spielstände und Einstellungen"), ("engine", "Game and engine", "Spiel und Engine")]
WORDS = {
    "title": ("Freelancer INI Reference", "Freelancer-INI-Referenz"),
    "search": ("Search guides, files, sections and keys", "Anleitungen, Dateien, Sektionen und Keys suchen"),
    "found": ("How the game finds the file", "Wie das Spiel die Datei findet"),
    "order": ("Order", "Reihenfolge"), "example": ("Example", "Beispiel"),
    "ignored": ("not used by the game", "vom Spiel nicht benutzt"), "unclear": ("effect not certain", "Wirkung nicht sicher"),
    "required": ("required", "nötig"), "append": ("several lines, all count", "mehrere Zeilen, alle zählen"),
    "last": ("several lines: the last one counts", "mehrere Zeilen: die letzte zählt"),
    "first": ("several lines: the first one counts", "mehrere Zeilen: die erste zählt"),
    "default": ("default", "Standard"), "optional": ("optional", "optional"), "open": ("other values are possible", "andere Werte sind möglich"),
    "also": ("also", "auch"),
    "retail": ("Original game", "Originalspiel"), "used": ("in {0} of {1} sections", "in {0} von {1} Sektionen"),
    "unused": ("not used in the original files", "in den Originaldateien nicht benutzt"),
    "usual": ("Usual order in the original game", "Übliche Reihenfolge im Originalspiel"), "source": ("Source", "Quelle"),
    "more": ("the last value can be repeated", "der letzte Wert kann wiederholt werden"),
    "about": ("What every section and key in the INI files of Freelancer (2003) does. Written from the decompiled source and by counting the original files.",
              "Was jede Sektion und jeder Key in den INI-Dateien von Freelancer (2003) bewirkt. Entstanden aus dem dekompilierten Quellcode und durch Auszählen der Originaldateien."),
    "help": ("Guides and FLAtlas help", "Anleitungen und FLAtlas-Hilfe"),
    "help_about": ("How to build systems, bases, factions and more, by hand and with FLAtlas. The same articles open in FLAtlas with F1.",
                   "Systeme, Basen, Fraktionen und mehr bauen, von Hand und mit FLAtlas. Dieselben Artikel öffnen sich in FLAtlas mit F1."),
    "guides": ("Guides", "Anleitungen"), "related": ("Related articles", "Verwandte Artikel"),
    "in_reference": ("In the INI reference", "In der INI-Referenz"), "path": ("Path", "Pfad"), "purpose": ("Purpose", "Zweck"),
    "playlist": ("All videos on YouTube", "Alle Videos auf YouTube"),
    "none": ("Nothing found.", "Nichts gefunden."), "to": ("to", "bis"), "at_least": ("at least", "mindestens"), "at_most": ("at most", "höchstens"),
}


def load(path):
    return json.loads(Path(path).read_text("utf-8"))


def retail_facts(block, names):
    """What the original files do with a key: how many sections have it, and its usual values."""
    facts = [block["keys"][name.lower()] for name in names if name.lower() in block["keys"]]
    if not facts:
        return None
    result = {"in": max(fact["in"] for fact in facts), "of": block["blocks"], "values": []}
    for value in facts[0]["values"]:
        entry = {"common": value["common"]} if value["distinct"] <= 12 else {"common": value["common"][:3], "distinct": value["distinct"]}
        if "min" in value and value["min"] != value["max"]:
            entry["min"], entry["max"] = value["min"], value["max"]
        result["values"].append(entry)
    return result


def reference():
    retail = load(ROOT / "generated/retail.json")
    common = {path.stem: load(path)["keys"] for path in (ROOT / "data/common").glob("*.json")}
    files = []
    for kind in load(ROOT / "data/filetypes.json"):
        data = load(ROOT / f"data/files/{kind['id']}.json")
        entry = {"id": kind["id"], "area": kind["area"], "paths": kind["paths"],
                 **{name: data[name] for name in ("title", "summary", "found")}, "sections": []}
        for section in data["sections"]:
            own = section.get("keys", [])
            taken = {name.lower() for key in own for name in [key["name"]] + key.get("aliases", [])}
            shared = [key for include in section.get("include", []) for key in common[include]]
            keys = []
            for key in shared + own:
                if key in shared and key["name"].lower() in taken:
                    continue
                if key in shared:
                    taken.add(key["name"].lower())
                keys.append(dict(key))
            blocks = retail.get(kind["id"], {}).get("sections", {})
            block = next((blocks[name.lower()] for name in [section["name"]] + section.get("aliases", []) if name.lower() in blocks), None)
            if block:
                for key in keys:
                    facts = retail_facts(block, [key["name"]] + key.get("aliases", []))
                    if facts:
                        key["retail"] = facts
            result = {name: value for name, value in section.items() if name not in ("keys", "include")}
            result["keys"] = keys
            if block:
                result["blocks"] = block["blocks"]
                read = {name.lower() for key in keys if key.get("status") != "ignored" for name in [key["name"]] + key.get("aliases", [])}
                result["usual"] = [fact["name"] for name, fact in block["keys"].items() if name in read]
            entry["sections"].append(result)
        files.append(entry)
    add_guides(files)
    return files


def add_guides(files):
    """The other direction of the "reference" blocks: every file and section names the articles about it."""
    titles = {language: {article["id"]: article["title"] for article in guides.articles(language).values()} for language in guides.LANGUAGES}
    for article in guides.articles("en").values():
        link = {"id": article["id"], "title": {language: titles[language][article["id"]] for language in guides.LANGUAGES}}
        for place in (place for block in article["blocks"] for place in block.get("places", [])):
            file_id, section_name, _ = guides.split_place(place)
            entry = next(entry for entry in files if entry["id"] == file_id)
            targets = [entry] + [section for section in entry["sections"] if section_name
                                 and section_name.lower() in [name.lower() for name in [section["name"]] + section.get("aliases", [])]]
            for target in targets:
                if link not in target.setdefault("guides", []):
                    target["guides"].append(link)


def anchor(*names):
    return ".".join(re.sub(r"[^a-z0-9_]+", "-", name.lower()) or "-" for name in names)


class Pages:
    def __init__(self, language, files, commit, version):
        self.language, self.files, self.commit, self.version = language, files, commit, version
        self.articles = list(guides.articles(language).values())

    def word(self, name):
        return WORDS[name][self.language == "de"]

    def text(self, value):
        """Escaped text; `code` becomes <code>."""
        escaped = html.escape(value[self.language])
        return re.sub(r"`([^`]+)`", r"<code>\1</code>", escaped).replace("\n", "<br>")

    def page(self, title, body, name):
        other = "en" if self.language == "de" else "de"
        return f"""<!DOCTYPE html>
<html lang="{self.language}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<link rel="alternate" hreflang="{other}" href="../{other}/{name}">
<link rel="stylesheet" href="../style.css">
<script src="../search.js" defer></script>
</head>
<body>
<div class="progress"></div>
<header><a class="home" href="index.html">{self.word("title")}</a>
<input id="search" type="search" placeholder="{self.word("search")}" aria-label="{self.word("search")}" data-none="{self.word("none")}" autocomplete="off">
<a href="../{other}/{name}" hreflang="{other}">{'Deutsch' if other == 'de' else 'English'}</a>
<a href="help.html">{self.word("guides")}</a>
<ul id="results" hidden></ul></header>
<main id="top">
{body}
</main>
<footer>{self.version} · <a href="https://github.com/flathack/Freelancer-INI-Reference">GitHub</a> · <a href="../reference.json">reference.json</a> · <a href="https://creativecommons.org/licenses/by/4.0/" rel="license">CC BY 4.0</a></footer>
</body>
</html>
"""

    def index(self):
        de = self.language == "de"
        count = sum(len(sec["keys"]) for f in self.files for sec in f["sections"])
        stats = f"{len(self.files)} {'Dateitypen' if de else 'file types'} · {count} {'Schlüssel' if de else 'keys'} · {len(self.articles)} {self.word('guides')}"
        body = [f"<div class='intro'><small>{stats}</small><h1>{self.word('title')}</h1><p>{self.word('about')}</p></div>",
                visual.display(de, landing=True),
                "<nav class='areas'>" + "".join(f"<a href='#{area}'>{titles[de]}</a>" for area, *titles in AREAS) + "</nav>"]
        for area, *titles in AREAS:
            files = [entry for entry in self.files if entry["area"] == area]
            body.append(f"<h2 id='{area}'>{titles[de]} <small>{len(files):02}</small></h2><dl class='files'>")
            for entry in files:
                body.append(f"<div><dt><a href='{entry['id']}.html'>{self.text(entry['title'])}</a> <small>{html.escape(entry['paths'][0])}</small></dt>"
                            f"<dd>{self.text(entry['summary'])}</dd></div>")
            body.append("</dl>")
        return self.page(self.word("title"), "\n".join(body), "index.html")

    def guide_links(self, thing):
        links = [f"<a href='help-{link['id']}.html'>{self.text(link['title'])}</a>" for link in thing.get("guides", [])]
        return f"<p class='facts'>{self.word('guides')}: {', '.join(links)}</p>" if links else ""

    def video_links(self, article=None):
        """The videos of an article, or all of them."""
        found = [video for video in guides.videos()["videos"] if article is None or article in video["articles"]]
        return "".join(f"<p class='video'>▶ <a href='https://www.youtube.com/watch?v={video['youtube'][self.language]}'>{self.text(video['title'])}</a>"
                       f" <small>YouTube, {video['length']}</small></p>" for video in found)

    def help(self):
        body = [f"<h1>{self.word('help')}</h1><p>{self.word('help_about')}</p>"]
        body.append(visual.display(self.language == "de", landing=True))
        for category in dict.fromkeys(article["category"] for article in self.articles):
            body.append(f"<h2>{html.escape(category)}</h2><dl class='files'>")
            body += [f"<div><dt><a href='help-{article['id']}.html'>{html.escape(article['title'])}</a></dt><dd>{html.escape(article['summary'])}</dd></div>"
                     for article in self.articles if article["category"] == category]
            body.append("</dl>")
        playlist = guides.videos()["playlist"][self.language]
        body.append(f"<h2>Videos</h2>{self.video_links()}<p><a href='https://www.youtube.com/playlist?list={playlist}'>{self.word('playlist')}</a></p>")
        return self.page(f"{self.word('help')} – {self.word('title')}", "\n".join(body), "help.html")

    def place(self, place):
        file_id, section, key = guides.split_place(place)
        title = next(self.text(entry["title"]) for entry in self.files if entry["id"] == file_id)
        if not section:
            return f"<a href='{file_id}.html'>{title}</a>"
        return f"<a href='{file_id}.html#{anchor(*filter(None, (section, key)))}'><code>[{html.escape(section)}]{' ' + html.escape(key) if key else ''}</code></a> <small>{title}</small>"

    def block(self, block, titles):
        kind = block["type"]
        lines = [f"<h2>{html.escape(block['title'])}</h2>" if block.get("title") else ""]
        if kind == "paragraph":
            lines.append(f"<p>{self.text({self.language: block['text']})}</p>")
        elif kind == "checklist":
            lines.append("<ul>" + "".join(f"<li>{self.text({self.language: item})}</li>" for item in block["items"]) + "</ul>")
        elif kind == "code":
            lines.append(f"<pre>{html.escape(block['text'])}</pre>")
        elif kind == "file-map":
            lines.append(f"<div class='wide'><table><tr><th>{self.word('path')}</th><th>{self.word('purpose')}</th></tr>" + "".join(
                f"<tr><td><code>{html.escape(item['path'])}</code></td><td>{self.text({self.language: item['purpose']})}</td></tr>" for item in block["items"]) + "</table></div>")
        elif kind == "reference":
            lines.append(f"<h2>{self.word('in_reference')}</h2><ul>" + "".join(f"<li>{self.place(place)}</li>" for place in block["places"]) + "</ul>")
        elif kind == "related":
            lines.append(f"<h2>{self.word('related')}</h2><ul>" + "".join(f"<li><a href='help-{other}.html'>{html.escape(titles[other])}</a></li>" for other in block["articleIds"]) + "</ul>")
        return "".join(lines)

    def article(self, article):
        titles = {other["id"]: other["title"] for other in self.articles}
        body = [f"<p><small><a href='help.html'>{self.word('help')}</a> · {html.escape(article['category'])}</small></p>",
                f"<h1>{html.escape(article['title'])}</h1><p>{html.escape(article['summary'])}</p>{self.video_links(article['id'])}"]
        if article["id"] == "atlas.sur-collision":
            body.append(visual.display(self.language == "de"))
        body += [self.block(block, titles) for block in article["blocks"]]
        return self.page(f"{article['title']} – {self.word('title')}", "\n".join(body), f"help-{article['id']}.html")

    def value(self, value):
        parts = [f"<b>{self.text(value['label'])}</b>" if "label" in value else "", html.escape(value["type"])]
        if value.get("of"):
            parts[-1] += f" ({html.escape(value['of'])})"
        if value.get("unit"):
            parts.append(html.escape(value["unit"]))
        if "min" in value and "max" in value:
            parts.append(f"{value['min']} {self.word('to')} {value['max']}")
        elif "min" in value or "max" in value:
            side = "min" if "min" in value else "max"
            parts.append(f"{self.word('at_least' if side == 'min' else 'at_most')} {value[side]}")
        if "default" in value:
            parts.append(f"{self.word('default')}: {html.escape(value['default']) or '–'}")
        if value.get("optional"):
            parts.append(self.word("optional"))
        if value.get("open"):
            parts.append(self.word("open"))
        line = ", ".join(part for part in parts if part)
        options = value.get("options", [])
        if any(self.language in option for option in options):
            line += "<ul class='options'>" + "".join(
                f"<li><code>{html.escape(str(option['value']))}</code>{' – ' + self.text(option) if self.language in option else ''}</li>"
                for option in options) + "</ul>"
        elif options:
            line += ": " + " ".join(f"<code>{html.escape(str(option['value']))}</code>" for option in options)
        return line

    def key(self, key, section, known_blocks):
        label = self.text(key["label"]) if "label" in key else html.escape(key["name"])
        tags = [name for name in (key.get("status"), "required" if key.get("required") else None, key.get("repeat")) if name]
        lines = [f"<div class='key {key.get('status', '')}' id='{anchor(section, key['name'])}'>"
                 f"<h4><a href='#{anchor(section, key['name'])}'>{label}</a> "
                 + " ".join(f"<span class='tag {tag}'>{self.word(tag)}</span>" for tag in tags) + "</h4>"]
        if key.get("aliases"):
            lines.append(f"<p class='aliases'>{self.word('also')}: " + ", ".join(f"<code>{html.escape(name)}</code>" for name in key["aliases"]) + "</p>")
        lines.append(f"<p>{self.text(key['summary'])}</p>")
        values = key.get("values", [])
        if values:
            lines.append(f"<ol class='values{' single' if len(values) == 1 else ''}'>" + "".join(f"<li>{self.value(value)}</li>" for value in values) + "</ol>")
        if key.get("list"):
            lines.append(f"<p class='facts'>{self.word('more')}</p>")
        if key.get("notes"):
            lines.append(f"<p class='notes'>{self.text(key['notes'])}</p>")
        facts = []
        if key.get("retail"):
            retail = key["retail"]
            spans = []
            for value in retail["values"]:
                span = f"{value['min']:g} … {value['max']:g}" if "min" in value else ", ".join(html.escape(word) for word in value["common"][:3])
                spans.append(span or "–")
            facts.append(f"{self.word('retail')}: {self.word('used').format(retail['in'], retail['of'])}"
                         + (f"; <code>{' | '.join(spans)}</code>" if spans else ""))
        elif known_blocks:
            facts.append(self.word("unused"))
        if key.get("source"):
            facts.append(f"{self.word('source')}: " + ", ".join(
                f"<a href='{SOURCE}{self.commit}/{html.escape(place)}'>{html.escape(place.rsplit('/', 1)[1].replace('#L', ':'))}</a>" for place in key["source"]))
        lines.append(f"<p class='facts'>{' · '.join(facts)}</p></div>")
        return "\n".join(lines)

    def file(self, entry):
        body = [f"<h1>{self.text(entry['title'])}</h1>",
                "<p class='paths'>" + " ".join(f"<code>{html.escape(path)}</code>" for path in entry["paths"]) + "</p>",
                f"<p>{self.text(entry['summary'])}</p><p><b>{self.word('found')}:</b> {self.text(entry['found'])}</p>{self.guide_links(entry)}",
                "<nav>" + " ".join(f"<a href='#{anchor(section['name'])}'>[{html.escape(section['name'])}]</a>" for section in entry["sections"]) + "</nav>"]
        for section in entry["sections"]:
            names = " ".join(f"[{html.escape(name)}]" for name in [section["name"]] + section.get("aliases", []))
            body.append(f"<section id='{anchor(section['name'])}'><h2>{names}</h2><p>{self.text(section['summary'])}</p>{self.guide_links(section)}")
            if section.get("order"):
                body.append(f"<p class='notes'><b>{self.word('order')}:</b> {self.text(section['order'])}</p>")
            if section.get("example"):
                body.append(f"<h3>{self.word('example')}</h3><pre>{html.escape(section['example'])}</pre>")
            if len(section.get("usual", [])) > 2:
                body.append(f"<details><summary>{self.word('usual')}</summary><p>" + ", ".join(
                    f"<code>{html.escape(name)}</code>" for name in section["usual"]) + "</p></details>")
            body += [self.key(key, section["name"], "blocks" in section) for key in section["keys"]]
            body.append("</section>")
        return self.page(f"{entry['title'][self.language]} – {self.word('title')}", "\n".join(body), f"{entry['id']}.html")

    def search(self):
        """[page and anchor, name, where, summary] for the search box."""
        rows = [[f"help-{article['id']}.html", article["title"], article["category"], article["summary"]] for article in self.articles]
        for entry in self.files:
            title = entry["title"][self.language]
            rows.append([f"{entry['id']}.html", title, " ".join(entry["paths"]), entry["summary"][self.language]])
            for section in entry["sections"]:
                rows.append([f"{entry['id']}.html#{anchor(section['name'])}", f"[{section['name']}]", title, section["summary"][self.language]])
                for key in section["keys"]:
                    names = [key["label"][self.language] if "label" in key else key["name"]] + key.get("aliases", [])
                    rows.append([f"{entry['id']}.html#{anchor(section['name'], key['name'])}", ", ".join(names),
                                 f"{title} [{section['name']}]", key["summary"][self.language]])
        return json.dumps(rows, ensure_ascii=False, separators=(",", ":"))


def main():
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "site"
    files = reference()
    commit = load(ROOT / "generated/engine_keys.json")["commit"]
    changed = subprocess.run(["git", "-C", ROOT, "log", "-1", "--format=%cs"], capture_output=True, text=True).stdout.strip()
    version = changed or date.today().isoformat()
    package = json.dumps({"schema": 1, "version": version, "license": "CC-BY-4.0", "sourceCommit": commit, "files": files},
                         ensure_ascii=False, separators=(",", ":")).encode()
    target.mkdir(parents=True, exist_ok=True)
    (target / "reference.json").write_bytes(package)
    (target / "index.json").write_text(json.dumps({"schema": 1, "version": version, "path": "reference.json", "size": len(package),
                                                   "sha256": hashlib.sha256(package).hexdigest()}, indent=1) + "\n")
    for path in (ROOT / "web").iterdir():
        shutil.copy(path, target / path.name)
    for language in ("en", "de"):
        pages = Pages(language, files, commit, version)
        (target / language).mkdir(exist_ok=True)
        (target / language / "index.html").write_text(pages.index(), "utf-8")
        (target / language / "search.json").write_text(pages.search(), "utf-8")
        for entry in files:
            (target / language / f"{entry['id']}.html").write_text(pages.file(entry), "utf-8")
        (target / language / "help.html").write_text(pages.help(), "utf-8")
        for article in pages.articles:
            (target / language / f"help-{article['id']}.html").write_text(pages.article(article), "utf-8")
    articles = guides.publish(target / "help")
    print(f"{articles} help articles, {len(files)} files, {sum(len(s['keys']) for f in files for s in f['sections'])} keys, {len(package) // 1024} KiB, version {version}")


main()
