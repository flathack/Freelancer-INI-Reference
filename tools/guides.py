"""The help articles and videos in help/: reading, checking and the package that FLAtlas downloads."""
import hashlib
import json
import re
import subprocess
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LANGUAGES = ("en", "de")
FIELDS = {"id", "language", "title", "summary", "category", "tags", "contexts", "blocks"}
BLOCKS = {
    "paragraph": {"title", "text"},
    "checklist": {"title", "items"},
    "file-map": {"title", "items"},
    "code": {"title", "language", "text"},
    "reference": {"places"},
    "related": {"articleIds"},
}
PRIVATE = re.compile(r"/home/|[A-Z]:\\+Users\\|\.ts\.net|192\.168\.|\blocalhost\b|@gmail", re.I)


def articles(language):
    """All articles of a language: file name -> article, sorted by title."""
    found = {path.name: json.loads(path.read_text("utf-8")) for path in (ROOT / "help/articles" / language).glob("*.json")}
    return dict(sorted(found.items(), key=lambda item: (item[1].get("category", ""), item[1].get("title", "").lower())))


def videos():
    return json.loads((ROOT / "help/videos.json").read_text("utf-8"))


def split_place(place):
    """'system/Zone/path_label' -> ('system', 'Zone', 'path_label'); what is missing is None."""
    parts = place.split("/")
    return tuple(parts + [None] * (3 - len(parts)))


def version():
    """The time of the last change to the help, UTC. Grows with every published change."""
    stamp = subprocess.run(["git", "-C", ROOT, "log", "-1", "--format=%ct", "--", "help"], capture_output=True, text=True).stdout.strip()
    changed = subprocess.run(["git", "-C", ROOT, "status", "--porcelain", "--", "help"], capture_output=True, text=True).stdout.strip()
    time = datetime.now(timezone.utc) if changed or not stamp else datetime.fromtimestamp(int(stamp), timezone.utc)
    return time.strftime("%Y.%m.%d.%H%M")


def publish(target):
    """Writes help/ as FLAtlas reads it: the articles, their list with checksums, and the videos."""
    entries = []
    file_titles = {path.stem: json.loads(path.read_text("utf-8"))["title"] for path in (ROOT / "data/files").glob("*.json")}
    for language in LANGUAGES:
        folder = target / "articles" / language
        folder.mkdir(parents=True, exist_ok=True)
        for name, article in articles(language).items():
            for block in article["blocks"]:
                if block["type"] == "reference":
                    block["titles"] = [file_titles[split_place(place)[0]][language] for place in block["places"]]
            data = json.dumps({"schema": 1, **article}, ensure_ascii=False, indent=1).encode() + b"\n"
            (folder / name).write_bytes(data)
            entries.append({**{field: article[field] for field in ("id", "language", "title", "summary", "category", "tags", "contexts")},
                            "path": f"articles/{language}/{name}", "sha256": hashlib.sha256(data).hexdigest()})
    index = {"schema": 1, "catalogVersion": version(), "defaultLanguage": "en", "languages": list(LANGUAGES), "articles": entries}
    (target / "guide-index.json").write_text(json.dumps(index, ensure_ascii=False, indent=1) + "\n", "utf-8")
    (target / "videos.json").write_text(json.dumps({"schema": 1, **videos()}, ensure_ascii=False, indent=1) + "\n", "utf-8")
    return len(entries)


def check(known_places, error):
    """known_places: file id -> {section in lower case -> set of keys in lower case}. error(where, text) takes what is wrong."""
    found = {language: articles(language) for language in LANGUAGES}
    ids = {article.get("id") for article in found["en"].values()}
    for language in LANGUAGES:
        for name in found["en"].keys() ^ found["de"].keys():
            if name in found[language]:
                error(f"help/{language}/{name}", "is missing in the other language")
        contexts = {}
        for name, article in found[language].items():
            where = f"help/{language}/{name}"
            if set(article) != FIELDS:
                error(where, f"fields {sorted(set(article) ^ FIELDS)} are missing or unknown")
                continue
            if f"{article['id']}.json" != name or article["language"] != language:
                error(where, "id or language is not that of the file")
            if not article["title"].strip() or not article["summary"].strip() or not article["blocks"]:
                error(where, "title, summary or text is missing")
            if match := PRIVATE.search(json.dumps(article, ensure_ascii=False)):
                error(where, f"contains a private address or path: {match.group()}")
            for context in article["contexts"]:
                if context in contexts:
                    error(where, f"context '{context}' already belongs to {contexts[context]}")
                contexts[context] = name
            for block in article["blocks"]:
                kind = block.get("type")
                if kind not in BLOCKS or set(block) - BLOCKS[kind] - {"type"}:
                    error(where, f"unknown block or field: {kind} {sorted(block)}")
                if kind in ("checklist", "file-map") and not block.get("items"):
                    error(where, f"{kind} without items")
                for other in block.get("articleIds", []):
                    if other not in ids:
                        error(where, f"article '{other}' does not exist")
                for place in block.get("places", []):
                    file, section, key = split_place(place)
                    keys = known_places.get(file, {}).get(section.lower()) if section else None
                    if file not in known_places or (section and keys is None) or (key and key.lower() not in keys):
                        error(where, f"'{place}' is not in the reference")
            other = found["de" if language == "en" else "en"].get(name)
            if language == "de" and other and set(other) == FIELDS:
                if other["contexts"] != article["contexts"] or other["tags"] != article["tags"]:
                    error(where, "contexts and tags differ from the English article")
                shape = [[(b.get("type"), len(b.get("items", [])), b.get("places"), b.get("articleIds")) for b in a["blocks"]]
                         for a in (article, other)]
                if shape[0] != shape[1]:
                    error(where, "blocks differ from the English article")
    for video in videos()["videos"]:
        for part in ("title", "youtube"):
            if set(video.get(part, {})) != set(LANGUAGES):
                error("help/videos.json", f"{video.get('id')}: '{part}' needs en and de")
        for article in video["articles"]:
            if article not in ids:
                error("help/videos.json", f"article '{article}' does not exist")
    return len(ids)
