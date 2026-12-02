#!/usr/bin/env python3
"""The mod's and vanilla's English text as records the style tools share.

Each loc value becomes a `Text` with its prose (markup replaced by a neutral
token), its kind (the rows of docs/guides/loc_style_guide.md § "Each kind of
text") and its chain (an event's namespace, else its loc file). The style
lint (check_loc_style.py), the Vale rule loader (vale_rules.py) and the corpus
report (loc_corpus_tells.py) all read text through here, so that a value means
the same thing to each of them.

Mod scope: localization/english/te_*_l_english.yml, without generated files,
te_unused and developer test benches. Vanilla comes from the committed
snapshot (vanilla_parsed/), never from the game, so all of this runs in CI.
"""
from __future__ import annotations

import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from mod_state import split_loc_line  # noqa: E402

LOC_DIR = REPO_ROOT / "localization" / "english"
VANILLA_DIR = REPO_ROOT / "vanilla_parsed"
VANILLA_LOC = "localization_english.json"
VANILLA_LOC_FILES = "localization_english_files.json"

KINDS: tuple[str, ...] = (
    "event_title", "event_desc", "event_flavor", "event_option",
    "modifier_desc", "law_desc", "tech_desc", "tooltip", "concept_desc", "je_text",
    "notification", "button", "setting_desc", "entity_desc", "name", "other",
)
# entity_desc: any other `*_desc`: a building's, a production method's, a monument's, a disaster's...
# The kinds whose sentences the corpus report reads: labels and leftovers are not prose.
PROSE_KINDS: frozenset[str] = frozenset(KINDS) - {"event_title", "button", "name", "other"}


@dataclass(frozen=True)
class Text:
    key: str
    value: str      # the loc value as written, escapes and markup included
    prose: str      # prose(value)
    kind: str
    chain: str
    file: str       # loc file name (mod) or the source path vanilla recorded ("" if unknown)
    line: int       # 1-based line in the mod file; 0 for vanilla
    trailing: str   # what follows the closing quote (mod: where # REVIEWED lives); "" for vanilla


# --- prose ---------------------------------------------------------------------------------

_MARKUP = re.compile(r"\[[^\]]*\]|\$[^$\s]*\$|@\w+!|#[A-Za-z0-9_;:,\[\]().']+\s|#!")
# A minus sign straight after a colour code and before a number, a data function or a spliced key
# (`#R -[value]%#!`, the mod's negative percentages) is a sign, not a dash: dropped before the markup becomes
# " X ", which would turn it into " X - X " for the spaced-hyphen rule (#1803).
_SIGNED_AFTER_CODE = re.compile(r"(#[A-Za-z_;:,\[\]().']+\s)-(?=[\d\[$])")
MARKUP_TOKEN = "X"


def prose(value: str) -> str:
    """The value as a reader sees its words: data functions, spliced keys and
    formatting codes replaced by a neutral token."""
    return _MARKUP.sub(f" {MARKUP_TOKEN} ", _SIGNED_AFTER_CODE.sub(r"\1", value))


# --- scope ---------------------------------------------------------------------------------

_SKIP_FILE = re.compile(r"_generated_|te_unused_|te_debug")
_SKIP_KEY = re.compile(r"^(?:te_debug|TE_DEBUG|te_tp_|te_tax_debug)")


def loc_files(loc_dir: Path = LOC_DIR) -> list[Path]:
    return sorted(p for p in Path(loc_dir).glob("te_*_l_english.yml") if not _SKIP_FILE.search(p.name))


# --- kinds and chains ----------------------------------------------------------------------

_EVENT_KEY = re.compile(r"^([A-Za-z_]\w*)\.(\d+)\.(\w+)$")
_TOOLTIP_SUFFIX = re.compile(r"(?:^|_)(?:tt|tooltip)(?:_?\d+)?$|^tt")


def _event_kind(suffix: str) -> str:
    if _TOOLTIP_SUFFIX.search(suffix):
        return "tooltip"
    first = suffix[0].lower()
    if first == "t":
        return "event_title"
    if first == "d":
        return "event_desc"
    if first == "f":
        return "event_flavor"
    return "event_option"


def kind_of(key: str, file: str, value: str = "") -> str:
    """The kind of text a key holds, from its suffix and file; `value` decides
    only whether a key no suffix rule claims is a name (four words or fewer)."""
    match = _EVENT_KEY.match(key)
    if match:
        return _event_kind(match.group(3))
    name = Path(file).name if file else ""
    if key.startswith("concept_") and key.endswith("_desc"):
        return "concept_desc"
    if key.startswith("law_") and key.endswith("_desc"):
        return "law_desc"
    if key.endswith("_modifier_desc"):
        return "modifier_desc"
    if key.startswith("setting_") and key.endswith("_desc"):
        return "setting_desc"
    if key.startswith("notification_"):
        return "notification"
    if key.startswith("je_"):
        return "je_text"
    if key.endswith("_button") or key.endswith("_button_desc"):
        return "button"
    if key.endswith("_tt") or key.endswith("_tooltip"):
        return "tooltip"
    if key.endswith("_desc"):
        # Vanilla keeps technology descriptions in inventions_l_english.yml and
        # modifier descriptions (static and type) in modifiers_l_english.yml.
        if "technolog" in name or "invention" in name:
            return "tech_desc"
        if "modifier" in name:
            return "modifier_desc"
        return "entity_desc"
    if value and len(words(prose(value))) <= 4:
        return "name"
    return "other"


def chain_of(key: str, file: str) -> str:
    """An event's namespace; otherwise its loc file's name, or, when the file is
    unknown, the key's first underscore-separated token."""
    match = _EVENT_KEY.match(key)
    if match:
        return match.group(1)
    if file:
        return Path(file).name
    return key.split("_", 1)[0]


# --- sentences and words -------------------------------------------------------------------

_ABBREVIATIONS = {"mr", "mrs", "ms", "dr", "st", "no", "vs", "etc", "e.g", "i.e", "u.s", "u.k", "jr", "sr", "gen", "col", "lt"}
_END = re.compile(r"[.!?]+[\"')\]]*")


def unescape(text: str) -> str:
    """A loc value's escaped line breaks and quotes as the characters they stand for."""
    return text.replace("\\n", "\n").replace('\\"', '"')


_unescape = unescape


def _split_line(line: str) -> list[str]:
    out, start, i = [], 0, 0
    while i < len(line):
        match = _END.match(line, i)
        if not match:
            # An attribution after a closing quote on the same line: `"We held." — Engineer`.
            if line[i] == "—" and i > start and line[start:i].rstrip().endswith('"'):
                out.append(line[start:i].strip())
                start = i
            i += 1
            continue
        end = match.end()
        rest = line[end:]
        if rest and not rest[0].isspace():
            i = end
            continue
        before = re.search(r"([A-Za-z.]+)$", line[start:match.start()])
        if match.group(0).startswith(".") and before and before.group(1).lower() in _ABBREVIATIONS:
            i = end
            continue
        nxt = rest.lstrip()[:1]
        if nxt and not (nxt.isupper() or nxt.isdigit() or nxt in "\"'(—"):
            i = end
            continue
        out.append(line[start:end].strip())
        start = i = end
    tail = line[start:].strip()
    if tail:
        out.append(tail)
    return [s for s in out if s]


def sentences(text: str) -> list[str]:
    """The sentences of a prose text. Escaped line breaks end a sentence; a
    closing quote stays with its sentence; an attribution line (`— Name`) is a
    sentence of its own."""
    out: list[str] = []
    for line in _unescape(text).split("\n"):
        if line.strip():
            out.extend(_split_line(line))
    return out


_WORD = re.compile(r"[A-Za-z0-9]+(?:['’][A-Za-z]+)?")


def words(text: str) -> list[str]:
    """Lowercased word tokens of a prose text, without the markup token."""
    return [w.lower() for w in _WORD.findall(_unescape(text)) if w != MARKUP_TOKEN]


# --- corpora -------------------------------------------------------------------------------

def mod_texts(loc_dir: Path = LOC_DIR) -> list[Text]:
    texts = []
    for path in loc_files(loc_dir):
        with open(path, encoding="utf-8-sig") as fh:
            for number, line in enumerate(fh, 1):
                parsed = split_loc_line(line)
                if not parsed:
                    continue
                key, value, trailing = parsed
                if _SKIP_KEY.match(key):
                    continue
                texts.append(Text(key, value, prose(value), kind_of(key, path.name, value),
                                  chain_of(key, path.name), path.name, number, trailing))
    return texts


def vanilla_texts(snapshot_dir: Path = VANILLA_DIR) -> list[Text]:
    snapshot_dir = Path(snapshot_dir)
    with open(snapshot_dir / VANILLA_LOC, encoding="utf-8") as fh:
        loc = json.load(fh)
    files: dict[str, str] = {}
    if (snapshot_dir / VANILLA_LOC_FILES).exists():
        with open(snapshot_dir / VANILLA_LOC_FILES, encoding="utf-8") as fh:
            # Stored inverted by vanilla_parsed.py: {file under the loc dir: [keys]}.
            files = {key: rel for rel, keys in json.load(fh).items() for key in keys}
    texts = []
    for key, value in loc.items():
        file = files.get(key, "")
        texts.append(Text(key, value, prose(value), kind_of(key, file, value),
                          chain_of(key, file), file, 0, ""))
    return texts
