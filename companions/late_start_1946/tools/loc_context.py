"""Say where each short text of the mod is used, for the translators.

A name or a label says little alone: "Li" is one of several Chinese characters, "Number 42" is a baseball shirt, "Eighty
Days" is a court order. translate_loc.py (scripts/i18n/, `--companion late_start_1946`) writes the line `contexts()` gives
for a key above it in the chunk an agent translates.

Usage, from anywhere in the repository:
    python3 companions/late_start_1946/tools/loc_context.py [KEY ...]     # print the context of these keys, or of all
"""

from __future__ import annotations

import csv
import glob
import os
import re
import sys
from collections import defaultdict

MOD = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MOST_USES = 3
LONGEST = 220
_EVENT = re.compile(r"^(\w+\.\d+)\s*=\s*\{", re.M)
_WORD = re.compile(r"\w+(?:\.\w+)*")


def _read(path: str) -> str:
    with open(path, encoding="utf-8-sig") as fh:
        return re.sub(r"#[^\n]*", "", fh.read())


def _english() -> dict[str, str]:
    texts = {}
    for path in glob.glob(os.path.join(MOD, "localization", "english", "**", "*.yml"), recursive=True):
        with open(path, encoding="utf-8-sig") as fh:
            texts.update(re.findall(r'^\s*([\w.\-]+):\d*\s*"(.*)"', fh.read(), re.M))
    return texts


def _notes() -> dict[tuple[str, str], str]:
    """(first name, last name) -> what data/leaders and data/culture say about the person."""
    notes = {}
    for path in glob.glob(os.path.join(MOD, "data", "leaders", "*.csv")):
        with open(path, encoding="utf-8-sig", newline="") as fh:
            for row in csv.DictReader(fh):
                notes[(row["first"], row["last"])] = f"{row['tag']}, {row['note']}"
    return notes


def _people(texts: dict[str, str], uses: dict[str, list[str]]) -> None:
    notes = _notes()
    for path in glob.glob(os.path.join(MOD, "common", "character_templates", "*.txt")):
        for name, body in re.findall(r"^(\w+)\s*=\s*\{(.*?)^\}", _read(path), re.M | re.S):
            keys = dict(re.findall(r"\b(first_name|last_name)\s*=\s*(\w+)", body))
            born = re.search(r"\bbirth_date\s*=\s*(\d+)", body)
            culture = re.search(r"\bculture\s*=\s*(?:cu:)?(\w+)", body)
            first, last = (texts.get(keys.get(part, ""), "") for part in ("first_name", "last_name"))
            about = notes.get((first, last)) or name
            line = f"{first} {last} ({culture.group(1) if culture else '?'}, born {born.group(1) if born else '?'}): {about}"
            for part, key in keys.items():
                uses[key].append(f"{part.replace('_', ' ')} of {line}")


def _military(texts: dict[str, str], uses: dict[str, list[str]]) -> None:
    for path in glob.glob(os.path.join(MOD, "common", "history", "military_formations", "*.txt")):
        tag = "?"
        for line in _read(path).splitlines():
            country = re.search(r"\bc:(\w+)", line)
            tag = country.group(1) if country else tag
            for key in _WORD.findall(line):
                if key in texts:
                    uses[key].append(f"{'warship' if 'create_ship' in line else 'army or fleet'} of {tag}")


def _events(texts: dict[str, str], uses: dict[str, list[str]]) -> None:
    for path in sorted(glob.glob(os.path.join(MOD, "events", "*.txt"))):
        text = _read(path)
        starts = list(_EVENT.finditer(text))
        for match, following in zip(starts, starts[1:] + [None]):
            event, option = match.group(1), None
            title = texts.get(event + ".t", event)
            for key in _WORD.findall(text[match.end(): following.start() if following else len(text)]):
                if key.startswith(event + "."):
                    option = key if texts.get(key) and not key.endswith((".t", ".d", ".f")) else option
                elif key in texts:
                    uses[key].append(f'event "{title}"' + (f', option "{texts[option]}"' if option else ""))


def _script(texts: dict[str, str], uses: dict[str, list[str]]) -> None:
    """Whatever else names the key: the journal entry, button or effect it stands in."""
    for path in sorted(glob.glob(os.path.join(MOD, "common", "**", "*.txt"), recursive=True)):
        folder = os.path.basename(os.path.dirname(path))
        if folder in ("character_templates", "static_modifiers", "parties") or os.sep + "history" + os.sep in path:
            continue
        for name, body in re.findall(r"^(\w+)\s*=\s*\{(.*?)^\}", _read(path), re.M | re.S):
            for key in dict.fromkeys(_WORD.findall(body)):
                if key in texts and key != name and "selfcheck" not in name:
                    label = f' "{texts[name]}"' if name in texts else ""
                    uses[key].append(f"{folder.replace('_', ' ')} {name}{label}")


def contexts() -> dict[str, str]:
    """Key -> one line on where it is used, for the texts some script names."""
    texts = _english()
    uses: dict[str, list[str]] = defaultdict(list)
    for source in (_people, _military, _events, _script):
        source(texts, uses)
    out = {}
    for key, places in uses.items():
        places = list(dict.fromkeys(place if len(place) <= LONGEST else place[:LONGEST] + "…" for place in places))
        more = f"; and {len(places) - MOST_USES} more" if len(places) > MOST_USES else ""
        out[key] = "; ".join(places[:MOST_USES]) + more
    return out


def main(keys: list[str]) -> int:
    found = contexts()
    for key in keys or sorted(found):
        print(f"{key}: {found.get(key, 'no use found')}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
