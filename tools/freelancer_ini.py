"""Reads Freelancer INI files, text and binary (BINI), as lists of sections."""
import struct
from pathlib import Path


def _binary(data):
    version, table = struct.unpack_from("<II", data, 4)
    if version != 1 or table > len(data):
        raise ValueError("not a BINI version 1 file")

    def text(offset):
        start = table + offset
        return data[start:data.index(b"\0", start)].decode("cp1252", "replace")

    sections, pos = [], 12
    while pos < table:
        name, count = struct.unpack_from("<HH", data, pos)
        pos += 4
        entries = []
        for _ in range(count):
            key, values = struct.unpack_from("<HB", data, pos)
            pos += 3
            parts = []
            for _ in range(values):
                kind = data[pos]
                if kind == 1:
                    parts.append(struct.unpack_from("<i", data, pos + 1)[0])
                elif kind == 2:
                    parts.append(round(struct.unpack_from("<f", data, pos + 1)[0], 6))
                else:
                    parts.append(text(struct.unpack_from("<I", data, pos + 1)[0]))
                pos += 5
            entries.append((text(key), parts))
        sections.append((text(name), entries))
    return sections


def _value(text):
    for kind in (int, float):
        try:
            return kind(text)
        except ValueError:
            pass
    return text


def _text(data):
    sections = []
    for line in data.decode("cp1252", "replace").splitlines():
        line = line.split(";", 1)[0].strip()
        if line.startswith("["):
            sections.append((line[1:].split("]", 1)[0].strip(), []))
        elif line and sections:
            key, equals, value = line.partition("=")
            parts = [_value(part.strip()) for part in value.split(",")] if equals else []
            sections[-1][1].append((key.strip(), parts))
    return sections


def read(path):
    """[(section name, [(key, [values])])] in file order."""
    data = Path(path).read_bytes()
    return _binary(data) if data[:4] == b"BINI" else _text(data)
