"""Machine-translation harness for the mod's localization.

The model never edits a `.yml`. This script does everything deterministic:

    prepare   pick the keys that need translating, split them into chunks, and
              write each chunk as a text file an agent translates, with the
              glossary it needs (mod terms already fixed, vanilla terms)
    merge     read the agents' output, check every value's markup against the
              English, and add what passes to the translation memory
    expand    write the copies of each template (`prepare --templates`) from
              its example's merged translation, for `merge` to check
    status    count translated, stale and missing keys
    respell   re-point translations whose English changed only from British to
              American spelling at the new English, so no agent redoes them

The translation memory (`i18n/<language>/tm/*.json`, committed) maps each loc
key to the English it was translated from and the translation. Keys are looked
up globally, so a key organize_loc.py moves between files keeps its
translation. When the English under a translated key changes, the key is
"stale": it is offered for translation again, with the English and translation
it had so the agent edits rather than retranslates. Until then the build ships
the old translation for a small wording change or English for a larger one
(`is_minor_change`).

Working files (chunks, agent output, reports) live under the gitignored
`build/i18n/<language>/`. The agent brief is `i18n/<language>/BRIEF.md`.

`--companion NAME`, before the command, translates the companion mod in
`companions/NAME/` instead. Its memory, terms and shared `BRIEF.md` live in
`companions/NAME/i18n/`, its working files in `build/i18n/companions/NAME/`,
and the main mod's memory and terms still feed its glossaries.

Usage:
    python3 scripts/i18n/translate_loc.py prepare --set names
    python3 scripts/i18n/translate_loc.py prepare --set all --files te_events --limit 1
    python3 scripts/i18n/translate_loc.py prepare --templates te_culture_merges_generated
    python3 scripts/i18n/translate_loc.py merge
    python3 scripts/i18n/translate_loc.py expand && python3 scripts/i18n/translate_loc.py merge x-001
    python3 scripts/i18n/translate_loc.py status
    python3 scripts/i18n/translate_loc.py --companion late_start_1946 --language spanish outdated
"""

from __future__ import annotations

import argparse
import contextlib
import difflib
import functools
import glob
import importlib.util
import json
import os
import re
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, REPO_ROOT)
sys.path.insert(0, os.path.join(REPO_ROOT, "scripts", "analysis"))

from check_loc_spelling import americanize_value  # noqa: E402
from check_localization_files import unescaped_quoted_splices  # noqa: E402
from mod_state import split_loc_line  # noqa: E402

ENGLISH_DIR = os.path.join(REPO_ROOT, "localization", "english")
SKIP_FILES = {"te_unused_l_english.yml"}  # keys no script references
# Developer test benches players never see; their loc is removed before release.
DEV_ONLY_FILES = {"te_debug_tax_l_english.yml"}

# German declines country names with the article baked in; vanilla defines
# these seven forms for every tag and dynamic name, and German text reaches
# them through GetAltName('<FORM>'). A language vanilla doesn't decline
# (Spanish) has no forms, and its text must keep GetName. Russian vanilla does
# decline (`GetAltName('RU_CL_RP')` and verb endings, issue #566), but its form
# set wasn't checked against the game when the Russian memory was made, so
# Russian keeps GetName for now and phrases around the name ("страна X").
COUNTRY_FORMS = {"german": ("NOM", "GEN", "DAT", "AKK", "VON", "IN", "NACH")}

# The translation-memory field holding each language's text.
TM_FIELDS = {"german": "de", "spanish": "es", "russian": "ru", "simp_chinese": "zh", "japanese": "ja", "korean": "ko",
             # Only the base game texts the mod overwrites (i18n/README.md § "Languages with a partial memory").
             "french": "fr", "polish": "pl", "braz_por": "pt", "turkish": "tr"}


# The companion mod being translated (a folder of `companions/`), or None for
# the main mod. Set for the length of a command by `companion()`.
_companion: str | None = None


@contextlib.contextmanager
def companion(name: str | None):
    """Point every path here at companions/<name> (None: at the main mod)."""
    global _companion
    if name is not None and not os.path.isdir(os.path.join(REPO_ROOT, "companions", name, "localization", "english")):
        raise ValueError(f"companions/{name} has no localization/english")
    before, _companion = _companion, name
    try:
        yield
    finally:
        _companion = before


def country_forms(language: str) -> tuple[str, ...]:
    return COUNTRY_FORMS.get(language, ())


def tm_field(language: str) -> str:
    return TM_FIELDS.get(language, language)

# Agents carry ~100k tokens of fixed context whatever the chunk, so fewer,
# larger chunks cost less; the key cap keeps label-heavy files (3-4 words a
# key) from producing chunks of thousands of lines.
DEFAULT_CHUNK_WORDS = 9000
DEFAULT_MAX_KEYS = 700


# --------------------------------------------------------------------------
# English source


@dataclass(frozen=True)
class Entry:
    file: str  # relative to localization/english, e.g. "te_events_l_english.yml"
    key: str
    en: str


def load_english(english_dir: str | None = None) -> list[Entry]:
    """Every English key in file order, `replace/` included, te_unused and the
    developer test benches skipped. The default folder is the main mod's, or
    the companion's (`companion()`)."""
    if english_dir is None:
        english_dir = ENGLISH_DIR if _companion is None else os.path.join(
            REPO_ROOT, "companions", _companion, "localization", "english")
    entries = []
    for path in sorted(glob.glob(os.path.join(english_dir, "**", "*.yml"), recursive=True)):
        rel = os.path.relpath(path, english_dir)
        if os.path.basename(rel) in SKIP_FILES | DEV_ONLY_FILES:
            continue
        with open(path, encoding="utf-8-sig") as fh:
            for line in fh:
                parsed = split_loc_line(line)
                if parsed:
                    entries.append(Entry(rel, parsed[0], parsed[1]))
    return entries


# A concept link with its own display text: `[Concept('concept_x', 'Text')]`.
_CONCEPT_TEXT = re.compile(r"\[Concept\(\s*'[^']*'\s*,\s*'([^']*)'\s*\)(?:\|[A-Za-z0-9+=\-%]*)?\]")


def plain_text(value: str) -> str:
    """The translatable words of a value, markup removed. A tag header goes
    whether a space, a `;` or the end of the value follows it, and with every
    plain name it combines (`#bold;yellow x` keeps only `x`; a value that is
    only a tag, `"#blue_value"`, has no words). A concept link's own display
    text is words: 104 labels made of one (`[Concept('concept_x','Funding')]`)
    shipped as English in every language until 2026-12-14."""
    value = _CONCEPT_TEXT.sub(lambda m: f" {m.group(1)} ", value)
    return re.sub(r"\$[^$]*\$|\[[^\]]*\]|#[a-zA-Z_]+(?:;[a-zA-Z_]+)*(?:[ ;]|$)|#!|@\w+!|\\n", " ", value)


def word_count(value: str) -> int:
    return len(plain_text(value).split())


# English grammar a value can carry with no word of its own: a possessive or
# plural ending on a splice ("[name]'s [form]", "[concept_x|E]s"), a lone
# article ("A $law_x$."), a decade ("1930s"). Skipped as markup, each shipped
# as English in every language until 2026-12-14.
_GRAMMAR_TOKEN = re.compile(r"['’]?s|an?|['’]?\d+s", re.IGNORECASE)


def needs_translation(value: str) -> bool:
    """False for values with nothing to translate (empty, only markup, or
    markup with figures and unit symbols such as °C, h or x)."""
    text = plain_text(value)
    if re.search(r"[A-Za-z]{2}", text):
        return True
    return any(_GRAMMAR_TOKEN.fullmatch(token.strip(".,:;!?()")) for token in text.split())


# --------------------------------------------------------------------------
# Selection: the glossary ("names") set


_DESCRIPTIVE_KEY = re.compile(
    r"(_desc|_tooltip|_tt|\.d|\.f|_flavor|_DESC|_TOOLTIP|_TT|_reason|_status|_goal|_explanation)$"
)
_NAME_PREFIXES = (
    "concept_", "je_", "law_", "lawgroup_", "institution_", "decree_", "principle_",
    "ideology_", "building_", "ig_", "movement_", "bg_",
    # Names whose prose sits in other files: two agents coined each twice.
    "amendment_", "banking_dash_mon_mandate_", "st_res_policy_",
)
_NAME_FILES = ("te_formable_countries", "te_goods_and_needs", "te_technologies")


def is_name_like(key: str, value: str) -> bool:
    if _DESCRIPTIVE_KEY.search(key):
        return False
    return 1 <= word_count(value) <= 6 and not re.search(r"[.!?:;]$", value.strip())


def is_glossary_entry(entry: Entry) -> bool:
    """The terms every other chunk should render consistently: names of
    concepts, journal entries, laws, institutions, buildings, technologies,
    formable countries and the vanilla keys the mod renames (`replace/`); for
    a companion mod also its countries, whose German forms only the names
    chunk offers."""
    if _companion is not None and is_country_name(entry):
        return True
    if not is_name_like(entry.key, entry.en):
        return False
    if entry.file.startswith("replace" + os.sep):
        return True
    if os.path.basename(entry.file).startswith(_NAME_FILES):
        return True
    return entry.key.startswith(_NAME_PREFIXES)


def is_country_name(entry: Entry) -> bool:
    """A formable tag (`AFU`) or dynamic country name (`dyn_c_...`); a
    language that declines them (German) needs its forms of each. So does a
    warlord state's name that vanilla forgot and the mod defines. A companion
    mod names its countries in any file: a tag, or a dynamic country name."""
    if _companion is not None:
        return bool(re.fullmatch(r"[A-Z][A-Z0-9]{2}", entry.key)) or entry.key in _dynamic_name_keys(_companion)
    if re.search(r"_(adj|ADJ)$", entry.key):
        return False
    if entry.key.startswith("rus_warlord_"):
        return True
    if not os.path.basename(entry.file).startswith("te_formable_countries"):
        return False
    return bool(re.fullmatch(r"[A-Z][A-Z0-9]{2}", entry.key)) or entry.key.startswith("dyn_c_")


@functools.lru_cache(maxsize=None)
def _dynamic_name_keys(name: str) -> frozenset[str]:
    """The `name = …` keys of a companion's common/dynamic_country_names."""
    keys = set()
    for path in glob.glob(os.path.join(REPO_ROOT, "companions", name, "common", "dynamic_country_names", "*.txt")):
        with open(path, encoding="utf-8-sig") as fh:
            keys.update(re.findall(r"^\s*name\s*=\s*(\w+)", fh.read(), re.M))
    return frozenset(keys)


# --------------------------------------------------------------------------
# Translation memory


def language_dirs(language: str) -> tuple[str, str]:
    """(committed dir with terms.json and tm/, gitignored working dir)."""
    if _companion is not None:
        return (
            os.path.join(REPO_ROOT, "companions", _companion, "i18n", language),
            os.path.join(REPO_ROOT, "build", "i18n", "companions", _companion, language),
        )
    return (
        os.path.join(REPO_ROOT, "i18n", language),
        os.path.join(REPO_ROOT, "build", "i18n", language),
    )


def tm_path_for(source_file: str, language: str) -> str:
    stem = source_file[: -len("_l_english.yml")] if source_file.endswith("_l_english.yml") else source_file
    return os.path.join(language_dirs(language)[0], "tm", stem + ".json")


def load_tm(language: str) -> dict[str, dict]:
    """key -> {"en": English translated from, "de"/<lang>: text, ["base": key]}"""
    tm: dict[str, dict] = {}
    for path in glob.glob(os.path.join(language_dirs(language)[0], "tm", "**", "*.json"), recursive=True):
        with open(path, encoding="utf-8") as fh:
            tm.update(json.load(fh))
    return tm


def reference_tm(language: str, tm: dict[str, dict]) -> dict[str, dict]:
    """What a chunk's glossary may quote: `tm`, and for a companion mod the
    main mod's memory under it."""
    if _companion is None:
        return tm
    with companion(None):
        return {**load_tm(language), **tm}


def reference_glossary_keys(entries: list[Entry]) -> set[str]:
    """The keys of `is_glossary_entry`, the main mod's too for a companion."""
    keys = {e.key for e in entries if is_glossary_entry(e)}
    if _companion is not None:
        with companion(None):
            keys |= {e.key for e in load_english() if is_glossary_entry(e)}
    return keys


def save_tm(tm: dict[str, dict], entries: list[Entry], language: str) -> None:
    """Write the TM split by the English file each key currently lives in.
    Derived keys (country forms) go with their base key; keys whose English is
    gone are dropped."""
    file_of = {e.key: e.file for e in entries}
    by_file: dict[str, dict] = defaultdict(dict)
    for key, record in tm.items():
        source = file_of.get(record.get("base", key))
        if source is not None:
            by_file[source][key] = record
    root = os.path.join(language_dirs(language)[0], "tm")
    wanted = set()
    for source, records in by_file.items():
        path = tm_path_for(source, language)
        wanted.add(os.path.normpath(path))
        os.makedirs(os.path.dirname(path), exist_ok=True)
        text = json.dumps(dict(sorted(records.items())), ensure_ascii=False, indent=1) + "\n"
        with open(path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
    for path in glob.glob(os.path.join(root, "**", "*.json"), recursive=True):
        if os.path.normpath(path) not in wanted:
            os.remove(path)


def is_minor_change(old_en: str, new_en: str) -> bool:
    """A wording tweak the old translation still covers. Short text (under six
    words: names, labels) must be unchanged apart from case, spacing and final
    punctuation, since a small edit there is usually a rename. Longer text needs
    the same numbers and 85% similarity. A change of spelling only, British to
    American as scripts/analysis/check_loc_spelling.py sweeps it (Licence to
    License), is minor at any length. A change in which `$key$` splices the
    text names (one added, removed or renamed) is never minor: a phrase
    replaced by a splice reads as a small edit, but the old translation still
    has the phrase (#1803). Anything else ships English until retranslated."""
    def norm(text: str) -> str:
        return re.sub(r"\s+", " ", text).strip().rstrip(".!?:;").casefold()

    if set(_DOLLAR.findall(old_en)) != set(_DOLLAR.findall(new_en)):
        return False
    if norm(old_en) == norm(new_en):
        return True
    if norm(americanize_value(old_en)[0]) == norm(new_en):
        return True
    if min(word_count(old_en), word_count(new_en)) < 6:
        return False
    if re.findall(r"\d+(?:[.,]\d+)?", old_en) != re.findall(r"\d+(?:[.,]\d+)?", new_en):
        return False
    return difflib.SequenceMatcher(None, old_en, new_en).ratio() >= 0.85


class Overlay:
    """What a language's loc file ships for each English key: the translation,
    or English where there is none yet or the English has changed too much
    (`is_minor_change`). Also yields the declined country-name forms that
    follow their base key. `counts` tallies what was shipped."""

    def __init__(self, tm: dict[str, dict], field: str):
        self.tm = tm
        self.field = field
        self.derived: dict[str, list[str]] = defaultdict(list)
        for key, record in tm.items():
            if "base" in record:
                self.derived[record["base"]].append(key)
        self.counts: Counter = Counter()

    def _usable(self, record: dict | None, en: str) -> str | None:
        if record is None:
            return None
        if record["en"] == en:
            return "translated"
        return "stale_kept" if is_minor_change(record["en"], en) else None

    def value(self, key: str, en: str) -> str:
        record = self.tm.get(key)
        status = self._usable(record, en) if record and "base" not in record else None
        if status is None:
            if needs_translation(en):
                self.counts["english" if record is None else "stale_english"] += 1
            return en
        self.counts[status] += 1
        return record[self.field]

    def extra_lines(self, key: str, en: str) -> list[tuple[str, str]]:
        lines = []
        for derived in sorted(self.derived.get(key, ()), key=_form_order):
            record = self.tm[derived]
            if self._usable(record, en):
                lines.append((derived, record[self.field]))
        return lines


_ALL_FORMS = tuple(form for forms in COUNTRY_FORMS.values() for form in forms)


def _form_order(key: str) -> int:
    form = key.rsplit("_", 1)[-1]
    return _ALL_FORMS.index(form) if form in _ALL_FORMS else len(_ALL_FORMS)


def load_overlay(language: str, field: str | None = None) -> Overlay | None:
    """The language's overlay, or None if it has no translation memory."""
    if not os.path.isdir(os.path.join(language_dirs(language)[0], "tm")):
        return None
    return Overlay(load_tm(language), field or tm_field(language))


def classify(entries: list[Entry], tm: dict[str, dict]) -> dict[str, list[Entry]]:
    """Split entries into translated / stale_minor / stale_major / missing / skip."""
    out: dict[str, list[Entry]] = defaultdict(list)
    for entry in entries:
        record = tm.get(entry.key)
        if not needs_translation(entry.en):
            out["skip"].append(entry)
        elif record is None:
            out["missing"].append(entry)
        elif record["en"] == entry.en:
            out["translated"].append(entry)
        elif is_minor_change(record["en"], entry.en):
            out["stale_minor"].append(entry)
        else:
            out["stale_major"].append(entry)
    return out


# --------------------------------------------------------------------------
# Markup check


_BRACKET = re.compile(r"\[[^\[\]]+\]")
_CONCEPT_PLAIN = re.compile(r"^\[concept_(\w+)(?:\|[A-Za-z]+)?\]$")
_CONCEPT_CALL = re.compile(r"^\[Concept\(\s*'concept_(\w+)'\s*,.*\)(?:\|[A-Za-z]+)?\]$", re.S)
_DOLLAR = re.compile(r"\$[A-Za-z0-9_.|+=\-%]+\$")
_ICON = re.compile(r"@[A-Za-z0-9_]+!")
_FORMAT_OPEN = re.compile(r"#(?!!)([a-zA-Z_]+)")
_ALT_NAME = re.compile(r"GetAltName(NoFlag|NoFormatting)?\('[A-Z]+'\)")


def _normalize_bracket(token: str) -> str:
    """Accessor forms German may legitimately swap in: GetAltName('DAT') for
    GetName, and a case flag (|l, |U) for capitalisation."""
    token = _ALT_NAME.sub(lambda m: "GetName" + (m.group(1) or ""), token)
    flags = re.search(r"\|([A-Za-z0-9+=\-%]*)\]$", token)
    if flags:
        kept = re.sub("[lUu]", "", flags.group(1))
        token = token[: flags.start()] + ("|" + kept if kept else "") + "]"
    return token


def markup_profile(value: str) -> dict[str, Counter]:
    concepts: Counter = Counter()
    brackets: Counter = Counter()
    for token in _BRACKET.findall(value):
        match = _CONCEPT_PLAIN.match(token) or _CONCEPT_CALL.match(token)
        if match:
            concepts[match.group(1)] += 1
        else:
            brackets[_normalize_bracket(token)] += 1
    rest = _BRACKET.sub(" ", value)
    return {
        "concept links": concepts,
        "[...] calls": brackets,
        "$...$ references": Counter(_DOLLAR.findall(rest)),
        "@icons!": Counter(_ICON.findall(rest)),
        "#format codes": Counter(_FORMAT_OPEN.findall(rest)),
        "#! closers": Counter({"#!": rest.count("#!")}),
        "\\n line breaks": Counter({"\\n": value.count("\\n")}),
    }


# The range of translated/English length (in characters) that passes without a
# warning. Chinese writes a word in one or two characters, so its text runs
# about a third the length of the English. Japanese, with its kana endings,
# runs a little longer: vanilla's Japanese is 0.16 to 1.1 times its English
# for 99% of lines, and its Korean 0.18 to 1.0.
LENGTH_RATIO = {"simp_chinese": (0.12, 1.0), "japanese": (0.15, 1.2), "korean": (0.18, 1.2)}


def check_translation(en: str, translated: str, language: str = "german") -> tuple[list[str], list[str]]:
    """(errors, warnings) for one translated value against its English."""
    errors, warnings = [], []
    if not translated.strip() and en.strip():
        return ["empty translation"], []
    if not country_forms(language) and _ALT_NAME.search(translated):
        # The markup profile reads GetAltName as GetName, but a form the
        # language doesn't define renders as nothing useful.
        errors.append(f"GetAltName: {language} has no declined country names; keep GetName")
    en_profile, tr_profile = markup_profile(en), markup_profile(translated)
    for name, expected in en_profile.items():
        got = tr_profile[name]
        if expected != got:
            lost = expected - got
            added = got - expected
            detail = []
            if lost:
                detail.append("missing " + ", ".join(f"{k}×{n}" for k, n in lost.items()))
            if added:
                detail.append("extra " + ", ".join(f"{k}×{n}" for k, n in added.items()))
            errors.append(f"{name}: " + "; ".join(detail))
    if "$" in _DOLLAR.sub("", translated) and "$" not in _DOLLAR.sub("", en):
        # The profile counts whole references, so a stray $ between two passes it.
        errors.append("$...$ references: a $ outside any reference")
    unescaped = unescaped_quoted_splices(translated)
    if unescaped:
        # 1.15 logs "missing required quote-escaping" for each one.
        errors.append("quote-escaping: " + ", ".join(unescaped) + " inside a quoted argument needs |q")
    # Characters, not words: German fuses compounds ("Ministry of Health" is
    # three words, "Gesundheitsministerium" one).
    en_plain, tr_plain = plain_text(en).strip(), plain_text(translated).strip()
    low, high = LENGTH_RATIO.get(language, (0.6, 2.2))
    if word_count(en) >= 4 and en_plain == tr_plain:
        warnings.append("identical to English")
    elif len(en_plain) >= 20 and tr_plain and not low <= len(tr_plain) / len(en_plain) <= high:
        warnings.append(f"length ratio {len(tr_plain) / len(en_plain):.2f}")
    return errors, warnings


# --------------------------------------------------------------------------
# Number format

# Languages that write 2,5 where English writes 2.5, and what each writes for
# the comma in 1,000, as vanilla's loc does: a point, or a no-break space.
THOUSANDS_SEPARATOR = {
    "german": ".", "braz_por": ".", "turkish": ".",
    "french": " ", "spanish": " ", "polish": " ", "russian": " ",
}
# Languages whose official loc mostly writes 10%, not 10 %.
CLOSED_PERCENT = {"german", "spanish", "russian", "simp_chinese", "japanese", "korean"}
_MARKUP = re.compile(r"\[[^\[\]]*\]|\$[^$]*\$|#[a-zA-Z_]+(?::\S*)?|@\w+!")
_EN_DECIMAL = re.compile(r"(?<![\w.,])\d+\.\d+(?![.,]?\d)")
_EN_THOUSANDS = re.compile(r"(?<![\w.,])\d{1,3}(?:,\d{3})+(?![.,]?\d)")


def _prose_segments(value: str) -> list[tuple[bool, str]]:
    """Split a value into (is_prose, text) runs; markup runs are left alone."""
    out, pos = [], 0
    for match in _MARKUP.finditer(value):
        out.append((True, value[pos:match.start()]))
        out.append((False, match.group(0)))
        pos = match.end()
    out.append((True, value[pos:]))
    return out


def localize_numbers(en: str, translated: str, language: str) -> str:
    """Rewrite the English-format numbers of `en` that the translation kept
    verbatim in its prose (2.5 -> 2,5, 1,000 -> 1.000 or 1 000). Numbers
    inside markup, and numbers the translator already converted, are left
    alone."""
    separator = THOUSANDS_SEPARATOR.get(language)
    if separator is None:
        return translated
    if language in CLOSED_PERCENT and not re.search(r"\d[  ]%", en):
        translated = "".join(
            re.sub(r"(\d)[  ]%", r"\1%", text) if is_prose else text
            for is_prose, text in _prose_segments(translated)
        )
    prose = " ".join(text for is_prose, text in _prose_segments(en) if is_prose)
    swaps = {n: n.replace(".", ",") for n in _EN_DECIMAL.findall(prose)}
    for n in _EN_THOUSANDS.findall(prose):
        swaps[n] = n.replace(",", separator)
        if separator == " ":
            # A translator types a plain space; a line break there would split the number.
            swaps[n.replace(",", " ")] = swaps[n]
    if not swaps:
        return translated
    pattern = re.compile(r"(?<![\w.,])(" + "|".join(map(re.escape, sorted(swaps, key=len, reverse=True))) + r")(?![.,]?\d)")
    return "".join(
        pattern.sub(lambda m: swaps[m.group(1)], text) if is_prose else text
        for is_prose, text in _prose_segments(translated)
    )


# --------------------------------------------------------------------------
# Quotation marks

# (outer open, outer close, inner open, inner close) as the official
# translation writes them.
QUOTES = {"german": ("„", "“", "‚", "‘"), "spanish": ("«", "»", "“", "”"), "russian": ("«", "»", "„", "“"),
          "simp_chinese": ("“", "”", "‘", "’"), "japanese": ("「", "」", "『", "』")}
# The marks a translator may type to open and to close a quotation. German's
# “ closes („…“) where Spanish's opens (“…”); Spanish leaves out ‘’, since
# its ’ is an apostrophe. Russian nests „…“ inside «…», so its “ closes too.
# Chinese writes “…” with ‘…’ inside, as the base game does; Japanese writes
# 「…」 with 『…』 inside, as its base game does.
QUOTE_MARKS = {"german": ("„‚", "“”‘"), "spanish": ("«“", "»”"), "russian": ("«„", "»“”"),
               "simp_chinese": ("“‘", "”’"), "japanese": ("「『", "」』")}
# Languages whose official translation keeps the English's straight quotes: \"…\"
# outside, '…' inside. The value is what each typographic mark is rewritten to.
STRAIGHT_QUOTES = {"korean": {"“": '\\"', "”": '\\"', "‘": "'", "’": "'"}}


def localize_quotes(value: str, language: str) -> str:
    """Rewrite the English's escaped straight quotes (`\\"…\\"`), and a mark
    of the wrong shape („…” for „…“, “…” outermost in Spanish), as the
    language's own quotation marks, nesting the inner pair inside an outer
    one. A value whose quotes don't pair up is returned unchanged. A language
    that keeps straight quotes (`STRAIGHT_QUOTES`) gets the reverse rewrite."""
    if language in STRAIGHT_QUOTES:  # markup left alone: a ' would end a call's argument
        table = str.maketrans(STRAIGHT_QUOTES[language])
        return "".join(text.translate(table) if is_prose else text for is_prose, text in _prose_segments(value))
    marks = QUOTES.get(language)
    if not marks:
        return value
    closers = QUOTE_MARKS[language][1]
    token_re = re.compile(r'\\"|[' + "".join(QUOTE_MARKS[language]) + "]")
    if not token_re.search(value):
        return value
    out, stack, pos = [], [], 0
    for match in token_re.finditer(value):
        out.append(value[pos:match.start()])
        pos = match.end()
        token = match.group(0)
        closing = (token == '\\"' and stack and stack[-1] == "esc") or (token in closers and stack)
        if closing:
            stack.pop()
            out.append(marks[1] if not stack else marks[3])
        elif token in closers:
            return value  # a closing mark with nothing open
        else:
            out.append(marks[0] if not stack else marks[2])
            stack.append("esc" if token == '\\"' else "typo")
    out.append(value[pos:])
    return value if stack else "".join(out)


# --------------------------------------------------------------------------
# Vanilla terms


def _load_vanilla(language: str) -> dict[str, str]:
    import path_constants

    root = os.path.join(path_constants.base_game_path, "game", "localization", language)
    values: dict[str, str] = {}
    for path in glob.glob(os.path.join(root, "**", "*.yml"), recursive=True):
        with open(path, encoding="utf-8-sig", errors="replace") as fh:
            for line in fh:
                parsed = split_loc_line(line)
                if parsed:
                    values[parsed[0]] = parsed[1]
    return values


class VanillaTerms:
    """Key-aligned vanilla English/target pairs, for per-chunk glossaries."""

    def __init__(self, language: str):
        self.language = language
        self.en = _load_vanilla("english")
        self.tr = _load_vanilla(language)
        by_term: dict[str, Counter] = defaultdict(Counter)
        for key, en in self.en.items():
            tr = self.tr.get(key)
            if not tr or tr == en or en != en.strip() or not 1 <= len(en.split()) <= 4:
                continue  # (tr == en: a vanilla line left untranslated says nothing)
            if re.search(r"[\[\]$#@\\|]", en + tr) or not re.match(r"[A-Z]", en):
                continue
            # A lone word matched in free text misleads more than it helps: a
            # button label ("At"), a short form ("Capital" = Hauptsitz), or a
            # concept in another sense ("Order" = military Befehl). Concepts a
            # chunk actually links are listed under REFERENCED KEYS instead.
            # Law, interest-group, institution and ideology names are the
            # exception: distinctive single words ("Serfdom", "Intelligentsia").
            if " " not in en and not (
                key.startswith(("law_", "lawgroup_", "ig_", "institution_", "ideology_"))
                and re.fullmatch(r"[a-z_]+", key) and not key.endswith(("_short", "_name"))
            ):
                continue
            weight = 5 if key.startswith("concept_") else 1
            by_term[en][tr] += weight
        self.terms = {en: counts.most_common(1)[0][0] for en, counts in by_term.items()}


def referenced_keys(text: str) -> set[str]:
    keys = set(re.findall(r"concept_\w+", text))
    keys |= {m for m in re.findall(r"\$([a-z][a-z0-9_]*)(?:\|[^$]*)?\$", text)}
    keys |= set(re.findall(r"Get\w*Type\('(\w+)'\)", text))
    return keys


def load_terms(language: str) -> dict[str, str]:
    """`i18n/<language>/terms.json`: terms coined during translation runs
    (English -> translation), fed back into later chunks' glossaries so
    parallel agents render a recurring term the same way. A companion's list
    adds to the main mod's and overrides it."""
    terms: dict[str, str] = {}
    if _companion is not None:
        with companion(None):
            terms = load_terms(language)
    path = os.path.join(language_dirs(language)[0], "terms.json")
    if os.path.exists(path):
        with open(path, encoding="utf-8") as fh:
            terms.update(json.load(fh))
    return terms


def _mentions(term: str, text: str) -> bool:
    """Whether `text` uses `term` as a whole word. A term of several words
    matches in any case ("diplomatic play" is the "Diplomatic Play"); a lone
    word only as written, since its lowercase form is often another word."""
    flags = re.IGNORECASE if " " in term else 0
    # Not after a hyphen: "Exchange-Rate Target" is not the "Rate Target",
    # nor "state-directed credit" the "Directed Credit".
    return bool(re.search(r"(?<![\w-])" + re.escape(term) + r"(?!\w)", text, flags))


def chunk_glossary(chunk: list[Entry], tm: dict[str, dict], vanilla: VanillaTerms | None,
                   glossary_keys: set[str], lang_field: str, cap: int = 160,
                   terms: dict[str, str] | None = None) -> list[str]:
    text = "\n".join(e.en for e in chunk)
    in_chunk = {e.key for e in chunk}
    lines = []
    # Concepts first: a chunk full of building names would otherwise push the
    # concepts (whose genders the translator needs) past the cap.
    refs = sorted(referenced_keys(text) - in_chunk, key=lambda k: (not k.startswith("concept_"), k))
    ref_lines = []
    for key in refs:
        if key in tm:
            ref_lines.append(f"#   {key} = {tm[key][lang_field]}   (mod)")
        elif vanilla and key in vanilla.tr:
            ref_lines.append(f"#   {key} = {vanilla.tr[key]}")
    if ref_lines:
        lines.append("# REFERENCED KEYS — what these links and $references$ insert (base form):")
        lines.extend(ref_lines[:cap])
    mod_terms = []
    folded = text.casefold()  # most names aren't in the chunk; a plain search rules them out faster than _mentions
    settled = {en.casefold() for en in terms or {}}
    for key in sorted(glossary_keys - in_chunk):
        record = tm.get(key)
        if record and " " not in record["en"].strip():
            continue  # a lone word ("Green", a veterancy level) is too ambiguous
        if record and record["en"].strip().casefold() in settled:
            continue  # the list below says otherwise: a companion's own "The Program"
        if record and record["en"] and record["en"].casefold() in folded and _mentions(record["en"], text):
            mod_terms.append(f"#   {record['en']} => {record[lang_field]}")
    for en, tr in (terms or {}).items():
        if _mentions(en, text):
            mod_terms.append(f"#   {en} => {tr}")
    if mod_terms:
        lines.append("# MOD TERMS — the mod's names, already fixed; use them wherever the English means that thing:")
        lines.extend(sorted(set(mod_terms), key=len, reverse=True)[:cap])
    if vanilla:
        hits = [t for t in vanilla.terms if t.casefold() in folded and _mentions(t, text)]
        hits.sort(key=lambda t: (-len(t.split()), t))
        if hits:
            title = vanilla.language.replace("_", " ").title()
            lines.append(f"# VANILLA TERMS — official {title} game terms; use them wherever the English means that thing:")
            lines.extend(f"#   {t} => {vanilla.terms[t]}" for t in hits[:cap])
    return lines


# --------------------------------------------------------------------------
# Templates
#
# A generated loc file (te_culture_merges_generated) repeats each line template
# once per copy, varying only its $...$ references and [...] script values.
# `prepare --templates` offers one example per template and `expand` writes
# the others from its translation, swapping in each line's own tokens.

TEMPLATE_TOKEN = re.compile(r"\$[^$\s]+\$|\[[^\[\]]*\]")
CONCEPT_DISPLAY = re.compile(r"\[Concept\(\s*'[^']*'\s*,\s*'([^']*)'\s*\)[^\[\]]*\]")


def template_signature(value: str) -> str:
    """The English with every token blanked: `$X$` for a reference, `[V]` for
    a script value. A concept call keeps the words it displays, `[V:Lunar
    Population]`: they get translated, so a swap could not find them in the
    example's text, and a line that displays other words is another template."""
    def blank(match: re.Match) -> str:
        token = match.group(0)
        if token.startswith("$"):
            return "$X$"
        display = CONCEPT_DISPLAY.fullmatch(token)
        words = TEMPLATE_TOKEN.sub("$X$", display.group(1)) if display else ""
        return f"[V:{words}]" if re.search(r"\w", words.replace("$X$", "")) else "[V]"

    return TEMPLATE_TOKEN.sub(blank, value)


def token_mapping(example_en: str, line_en: str) -> dict[str, str] | None:
    """Example token -> the line's token in its place, or None if the two
    aren't one template: different blanked text, or an example token that
    maps to two different tokens."""
    if template_signature(example_en) != template_signature(line_en):
        return None
    mapping: dict[str, str] = {}
    for mine, theirs in zip(TEMPLATE_TOKEN.findall(example_en), TEMPLATE_TOKEN.findall(line_en)):
        if mapping.setdefault(mine, theirs) != theirs:
            return None
    return mapping


def _markup_names(value: str) -> Counter:
    return Counter(name for token in TEMPLATE_TOKEN.findall(value) for name in re.findall(r"\w+", token))


def expand_template(example_en: str, example_text: str, line_en: str) -> tuple[str | None, str | None]:
    """(the line's text, None), made from the example's text (its translation,
    or its English) by swapping each example token that differs for the
    line's, in one alternation, longest token first; or (None, why not).

    Fails where a swapped-out token survives: a name inside it (`dixie`,
    `te_cm_held_american_dixie`) still appears in the result's markup more
    often than in the line's English. That happens where the translation
    altered a varying token (a case flag, a concept call's display text), so
    its literal form wasn't there to swap."""
    mapping = token_mapping(example_en, line_en)
    if mapping is None:
        return None, "not the same template"
    swaps = {mine: theirs for mine, theirs in mapping.items() if mine != theirs}
    if not swaps:
        return example_text, None
    pattern = re.compile("|".join(map(re.escape, sorted(swaps, key=len, reverse=True))))
    result = pattern.sub(lambda m: swaps[m.group(0)], example_text)
    gone = set()
    for mine, theirs in swaps.items():
        gone |= set(re.findall(r"\w+", mine)) - set(re.findall(r"\w+", theirs))
    have, want = _markup_names(result), _markup_names(line_en)
    survivors = sorted(name for name in gone if have[name] > want[name])
    if survivors:
        return None, "the example's text keeps its own " + ", ".join(survivors) + " where this line needs its own"
    return result, None


def template_groups(entries: list[Entry], translations: dict[str, str] | None = None) -> list[list[Entry]]:
    """Group lines that repeat one template, in the order given; the first
    line of each group is its example. A line joins an example only if the
    two have the same English with every token blanked, the tokens map
    position by position with no example token mapping to two different
    ones, and swapping them turns the example's English into the line's.
    Otherwise it starts its own group. An example with a translation in
    `translations` takes a line only if its translation expands onto it."""
    groups: dict[str, list[list[Entry]]] = defaultdict(list)
    ordered: list[list[Entry]] = []
    for entry in entries:
        for group in groups[template_signature(entry.en)]:
            example = group[0]
            if expand_template(example.en, example.en, entry.en)[0] != entry.en:
                continue
            if translations and example.key in translations and \
                    expand_template(example.en, translations[example.key], entry.en)[0] is None:
                continue
            group.append(entry)
            break
        else:
            group = [entry]
            groups[template_signature(entry.en)].append(group)
            ordered.append(group)
    return ordered


def varying_tokens(example: Entry, lines: list[Entry]) -> list[str]:
    """The example's tokens that some of `lines` replace, in order."""
    out: list[str] = []
    for line in lines:
        for mine, theirs in (token_mapping(example.en, line.en) or {}).items():
            if mine != theirs and mine not in out:
                out.append(mine)
    order = TEMPLATE_TOKEN.findall(example.en)
    return sorted(out, key=order.index)


def plan_templates(pending: list[Entry], translated: list[Entry], tm: dict[str, dict], field: str,
                   prefixes: list[str]) -> dict[str, Entry]:
    """Sibling key -> its example, for the pending lines of files whose name
    starts with one of `prefixes`. Translated lines of those files are tried
    as examples first, so a template already in the memory needs no agent: a
    new copy, or a copy whose English changed only in its tokens, expands from
    it at once. Stale lines group like missing ones; the example of a template
    whose English changed is offered again, and its siblings are expanded from
    the new translation. Country names (declined in German) are left out."""
    def templated(entry: Entry) -> bool:
        return os.path.basename(entry.file).startswith(tuple(prefixes)) and not is_country_name(entry)

    seeds = [e for e in translated if templated(e)]
    candidates = [e for e in pending if templated(e)]
    waiting = {e.key for e in candidates}
    groups = template_groups(seeds + candidates, {e.key: tm[e.key][field] for e in seeds})
    return {line.key: group[0] for group in groups for line in group[1:] if line.key in waiting}


def _template_comment(info: dict) -> str:
    return (f"# TEMPLATE: the script copies this translation to {info['copies']} more lines, replacing "
            + ", ".join(info["varying"]) + " with each line's own. Keep those exactly as written (no case flag,"
            " no GetAltName), and word the line so it reads right whatever they insert.")


# --------------------------------------------------------------------------
# Chunking


def _group_stem(key: str) -> str:
    if "." in key:
        return key.rsplit(".", 1)[0]
    return re.sub(r"_(desc|tooltip|tt|flavor|short|plural|possessive|adj|ADJ|DESC|TOOLTIP)$", "", key)


def split_chunks(entries: list[Entry], budget: int, max_keys: int = 10**9) -> list[list[Entry]]:
    """Consecutive entries up to ~budget words or max_keys keys; never split a
    file mid-group (an event's .t/.d/.f/.a lines, a name and its _desc)."""
    chunks: list[list[Entry]] = []
    current: list[Entry] = []
    words = 0
    for entry in entries:
        boundary = (
            current
            and (words >= budget or len(current) >= max_keys)
            and (entry.file != current[-1].file or _group_stem(entry.key) != _group_stem(current[-1].key))
        )
        if boundary:
            chunks.append(current)
            current, words = [], 0
        current.append(entry)
        words += word_count(entry.en)
    if current:
        chunks.append(current)
    return chunks


def _loc_line(key: str, value: str) -> str:
    return f' {key}:0 "{value}"'


def write_chunk(path: str, chunk_id: str, chunk: list[Entry], glossary: list[str],
                country_names: list[Entry], language: str,
                previous: dict[str, dict] | None = None, lang_field: str = "de",
                templates: dict[str, dict] | None = None, context: dict[str, str] | None = None) -> None:
    """`previous` holds the TM records of stale keys: each such line is shown
    with the English its current translation was made from and that
    translation, so the agent updates it rather than starting over.
    `templates` marks the template examples (`prepare --templates`): example
    key -> {"copies": siblings, "varying": the tokens `expand` swaps}.
    `context` says where a key is used (`loc_context`)."""
    templates = templates or {}
    context = context or {}
    lines = [
        f"# CHUNK {chunk_id} — translate into {language}. Instructions: i18n/{language}/BRIEF.md",
        f"# {len(chunk)} lines to translate" + (f", plus the declined forms of {len(country_names)} country names" if country_names else "")
        + (f"; {len(templates)} of them are templates for other lines (# TEMPLATE)" if templates else ""),
        "#",
        *glossary,
        "#",
        "# === LINES ===",
    ]
    current_file = None
    for entry in chunk:
        if entry.file != current_file:
            current_file = entry.file
            lines.append(f"# --- from {entry.file}")
        if entry.key in templates:
            lines.append(_template_comment(templates[entry.key]))
        if entry.key in context:
            lines.append(f"# CONTEXT: {context[entry.key]}")
        record = (previous or {}).get(entry.key)
        if record:
            lines.append(f"# PREVIOUS ENGLISH: {record['en']}")
            lines.append(f"# PREVIOUS TRANSLATION: {record[lang_field]}")
        lines.append(_loc_line(entry.key, entry.en))
    if country_names:
        lines.append("#")
        lines.append("# === COUNTRY NAME FORMS === for each name below write "
                     + ", ".join(f"<KEY>_{f}" for f in country_forms(language)) + " (BRIEF.md § Country names)")
        for entry in country_names:
            lines.append(_loc_line(entry.key, entry.en))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines) + "\n")


def loc_context() -> dict[str, str]:
    """Key -> where it is used, for a companion mod that has a
    `tools/loc_context.py` to say so; empty otherwise."""
    if _companion is None:
        return {}
    path = os.path.join(REPO_ROOT, "companions", _companion, "tools", "loc_context.py")
    if not os.path.exists(path):
        return {}
    spec = importlib.util.spec_from_file_location("loc_context", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.contexts()


# --------------------------------------------------------------------------
# Commands


def cmd_prepare(args) -> int:
    language, lang_field = args.language, args.field
    entries = load_english()
    by_key = {e.key: e for e in entries}
    tm = load_tm(language)
    state = classify(entries, tm)
    pending = state["missing"] + state["stale_minor"] + state["stale_major"]
    order = {e.key: i for i, e in enumerate(entries)}
    pending.sort(key=lambda e: order[e.key])
    glossary_keys = {e.key for e in entries if is_glossary_entry(e)}
    known_keys, known_tm = reference_glossary_keys(entries), reference_tm(language, tm)

    country_names: list[Entry] = []
    in_set = (lambda e: e.key in glossary_keys) if args.set == "names" else (lambda e: e.key not in glossary_keys)
    pending = [e for e in pending if in_set(e)]
    if args.set == "names" and country_forms(language):
        country_names = [e for e in pending if is_country_name(e)]
    if args.files:
        pending = [e for e in pending if any(os.path.basename(e.file).startswith(f) for f in args.files)]
    # Template files: only one example per template goes to an agent; `expand`
    # writes the rest (its siblings) once the examples have merged.
    example_of: dict[str, Entry] = {}
    if args.templates:
        translated = [e for e in state["translated"] if in_set(e)]
        example_of = plan_templates(pending, translated, tm, lang_field, args.templates)
        pending = [e for e in pending if e.key not in example_of]
    if not pending and not example_of:
        print("Nothing to translate.")
        return 0

    budget = 10**9 if args.set == "names" else args.chunk_words
    chunks = split_chunks(pending, budget, 10**9 if args.set == "names" else args.max_keys) if pending else []
    if args.limit:
        chunks = chunks[: args.limit]
    # A sibling whose example sits in no chunk written now waits for a later run.
    offered = {e.key for chunk in chunks for e in chunk}
    example_of = {k: ex for k, ex in example_of.items() if ex.key in offered or tm.get(ex.key, {}).get("en") == ex.en}
    siblings_of: dict[str, list[Entry]] = defaultdict(list)
    for key, example in example_of.items():
        siblings_of[example.key].append(by_key[key])

    vanilla = None if args.no_vanilla or not chunks else VanillaTerms(language)
    terms = load_terms(language)
    context = loc_context()
    work = language_dirs(language)[1]
    chunk_dir = os.path.join(work, "chunks")
    manifest_path = os.path.join(work, "manifest.json")
    manifest = {}
    if os.path.exists(manifest_path):
        with open(manifest_path, encoding="utf-8") as fh:
            manifest = json.load(fh)
    prefix = "names" if args.set == "names" else "c"
    start = 1 + sum(1 for cid in manifest if cid.startswith(prefix + "-"))
    for n, chunk in enumerate(chunks, start=start):
        chunk_id = f"{prefix}-{n:03d}"
        glossary = chunk_glossary(chunk, known_tm, vanilla, known_keys, lang_field,
                                  cap=400 if args.set == "names" else 160, terms=terms)
        names_here = [e for e in country_names if e in chunk]
        previous = {e.key: tm[e.key] for e in chunk if e.key in tm}
        templates = {e.key: {"copies": len(siblings_of[e.key]), "varying": varying_tokens(e, siblings_of[e.key])}
                     for e in chunk if e.key in siblings_of}
        write_chunk(os.path.join(chunk_dir, chunk_id + ".txt"), chunk_id, chunk, glossary, names_here, language,
                    previous, lang_field, templates, context)
        manifest[chunk_id] = {
            "keys": {e.key: e.en for e in chunk},
            "country_names": [e.key for e in names_here],
            "words": sum(word_count(e.en) for e in chunk),
            "previous": previous,
        }
        if templates:
            manifest[chunk_id]["templates"] = templates
        print(f"{chunk_id}: {len(chunk)} keys, {manifest[chunk_id]['words']} words, "
              f"{len(glossary)} glossary lines"
              + (f", {len(templates)} template examples" if templates else "")
              + f" -> {os.path.relpath(os.path.join(chunk_dir, chunk_id + '.txt'), REPO_ROOT)}")
    if example_of:
        # Written by `expand`, not an agent; `merge` checks it like any chunk.
        expand_id = f"x-{1 + sum(1 for cid in manifest if cid.startswith('x-')):03d}"
        manifest[expand_id] = {
            "keys": {k: by_key[k].en for k in example_of},
            "country_names": [],
            "words": sum(word_count(by_key[k].en) for k in example_of),
            "examples": {k: ex.key for k, ex in example_of.items()},
            "example_en": {ex.key: ex.en for ex in example_of.values()},
        }
        from_memory = sum(1 for ex in example_of.values() if ex.key not in offered)
        print(f"{expand_id}: {len(example_of)} template copies of {len(siblings_of)} examples"
              + (f" ({from_memory} from translations already in the memory)" if from_memory else "")
              + "; run `expand` once the examples have merged, then `merge` it")
    os.makedirs(work, exist_ok=True)
    with open(manifest_path, "w", encoding="utf-8") as fh:
        json.dump(manifest, fh, indent=1)
    return 0


def cmd_refresh(args) -> int:
    """Rebuild the given chunks' files (glossary header included) from the
    manifest, keeping each chunk's keys: picks up terms and TM entries added
    since `prepare`, for chunks no agent has started yet. `--no-vanilla`, as
    for `prepare`, leaves out the base game's terms where there is no game."""
    language, lang_field = args.language, args.field
    entries = load_english()
    by_key = {e.key: e for e in entries}
    tm = load_tm(language)
    known_keys, known_tm = reference_glossary_keys(entries), reference_tm(language, tm)
    vanilla = None if getattr(args, "no_vanilla", False) is True else VanillaTerms(language)
    terms = load_terms(language)
    context = loc_context()
    work = language_dirs(language)[1]
    with open(os.path.join(work, "manifest.json"), encoding="utf-8") as fh:
        manifest = json.load(fh)
    for cid in args.chunks:
        info = manifest[cid]
        if "examples" in info:
            print(f"{cid}: template copies, written by `expand`; nothing to refresh")
            continue
        chunk = [by_key[k] for k in info["keys"] if k in by_key]
        names_here = [by_key[k] for k in info.get("country_names", []) if k in by_key]
        glossary = chunk_glossary(chunk, known_tm, vanilla, known_keys, lang_field, terms=terms,
                                  cap=400 if cid.startswith("names-") else 160)
        write_chunk(os.path.join(work, "chunks", cid + ".txt"), cid, chunk, glossary, names_here, language,
                    info.get("previous"), lang_field, info.get("templates"), context)
        print(f"{cid}: {len(chunk)} keys, {len(glossary)} glossary lines")
    return 0


def cmd_expand(args) -> int:
    """Write each template-copies chunk's output (`out/x-NNN.01.txt`) from its
    examples' merged translations, for `merge` to check like any chunk. A
    copy is left out, and stays pending, while its example has no translation
    of the English it was grouped by (not merged yet, or rejected), when
    either line's English has changed since `prepare`, or when the swap
    leaves the example's own tokens in place (`expand_template`)."""
    language, lang_field = args.language, args.field
    current = {e.key: e.en for e in load_english()}
    tm = load_tm(language)
    work = language_dirs(language)[1]
    with open(os.path.join(work, "manifest.json"), encoding="utf-8") as fh:
        manifest = json.load(fh)
    chunk_ids = args.chunks or sorted(cid for cid, info in manifest.items() if "examples" in info)
    report, skipped_total = {}, 0
    for cid in chunk_ids:
        info = manifest[cid]
        if "examples" not in info:
            print(f"{cid}: not a template-copies chunk (those are x-NNN)")
            continue
        lines, skipped, kinds = [], {}, Counter()
        for key, en in info["keys"].items():
            example = info["examples"][key]
            example_en = info["example_en"][example]
            record = tm.get(example)
            detail = None
            if current.get(key) != en or current.get(example) != example_en:
                kind = "English changed since prepare; prepare again"
            elif record is None or record["en"] != example_en:
                kind = "example not translated (not merged yet, or rejected)"
            else:
                value, detail = expand_template(example_en, record[lang_field], en)
                if value is not None:
                    lines.append(_loc_line(key, value))
                    continue
                kind = "the example's translation altered a token the swap replaces"
            skipped[key] = f"{detail or kind} (example {example})"
            kinds[kind] += 1
        path = os.path.join(work, "out", cid + ".01.txt")
        for old in glob.glob(os.path.join(work, "out", cid + ".*.txt")):
            os.remove(old)
        if lines:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8", newline="\n") as fh:
                fh.write("\n".join(lines) + "\n")
        report[cid] = {"written": len(lines), "skipped": skipped}
        skipped_total += len(skipped)
        print(f"{cid}: {len(lines)} lines written, {len(skipped)} left pending"
              + "".join(f"\n    {n}: {kind}" for kind, n in kinds.most_common()))
    with open(os.path.join(work, "expand_report.json"), "w", encoding="utf-8") as fh:
        json.dump(report, fh, ensure_ascii=False, indent=1)
    if report:
        print(f"Now merge {' '.join(report)}. Report: "
              f"{os.path.relpath(os.path.join(work, 'expand_report.json'), REPO_ROOT)}")
    return 1 if skipped_total else 0


def repair_bare_quotes(line: str, language: str = "german") -> str | None:
    """The value of a line whose text runs on past a bare `"` (the model closed
    „a quotation" with a plain quote mark): everything up to the line's last
    `"`, with each bare `"` inside turned into the language's opening or
    closing mark („ or “) by whether a quotation is open, or escaped (`\\"`)
    in a language that keeps straight quotes. None if the line doesn't have
    that shape, or the language has no marks listed."""
    if language in STRAIGHT_QUOTES:
        opening = closing = '\\"'
    elif language in QUOTES:
        opening, closing = QUOTES[language][:2]
    else:
        return None
    start = line.find('"', line.find(":"))
    end = line.rstrip().rfind('"')
    if start == -1 or end <= start:
        return None
    inner = line[start + 1:end]
    out, depth, i = [], 0, 0
    while i < len(inner):
        c = inner[i]
        if c == "\\" and i + 1 < len(inner):
            out.append(inner[i:i + 2])
            i += 2
            continue
        if c == opening:
            depth += 1
        elif c == closing:
            depth = max(0, depth - 1)
        elif c == '"':
            c = closing if depth else opening
            depth = depth - 1 if depth else 1
        out.append(c)
        i += 1
    return "".join(out)


def read_output(work: str, chunk_id: str, language: str = "german") -> tuple[dict[str, str], set[str]]:
    """Every `key:0 "value"` line from the agent's output part files, and the
    keys whose line had to be repaired (`repair_bare_quotes`): text after the
    first closing quote, where `split_loc_line` (and so every loc tool here) cuts
    the value."""
    values: dict[str, str] = {}
    repaired: set[str] = set()
    for path in sorted(glob.glob(os.path.join(work, "out", chunk_id + ".*.txt"))):
        with open(path, encoding="utf-8-sig") as fh:
            for line in fh:
                parsed = split_loc_line(line)
                if not parsed:
                    continue
                values[parsed[0]] = parsed[1]
                trailing = parsed[2].strip()
                if trailing and not trailing.startswith("#"):
                    fixed = repair_bare_quotes(line, language)
                    if fixed is not None:
                        values[parsed[0]] = fixed
                        repaired.add(parsed[0])
    return values, repaired


def cmd_merge(args) -> int:
    language, lang_field = args.language, args.field
    entries = load_english()
    by_key = {e.key: e for e in entries}
    tm = load_tm(language)
    work = language_dirs(language)[1]
    with open(os.path.join(work, "manifest.json"), encoding="utf-8") as fh:
        manifest = json.load(fh)
    chunk_ids = args.chunks or sorted(manifest)
    report = {}
    totals = Counter()
    for chunk_id in chunk_ids:
        output, repaired = read_output(work, chunk_id, language)
        if not output:
            continue
        info = manifest[chunk_id]
        source_en = info["keys"]
        expected = list(source_en)
        expected += [f"{k}_{form}" for k in info.get("country_names", []) for form in country_forms(language)]
        rejects, warns, accepted = {}, {}, 0
        for key in expected:
            if key not in output:
                rejects[key] = ["missing from output"]
                continue
            base = key if key in source_en else key.rsplit("_", 1)[0]
            if base not in by_key:
                rejects[key] = ["English key no longer exists"]
                continue
            en = source_en[base]
            value = output[key]
            if key == base:
                errors, warnings = check_translation(en, value, language)
            else:
                errors, warnings = ([] if value.strip() else ["empty translation"]), []
            if key in repaired:
                opening, closing = QUOTES.get(language, ('\\"', '\\"'))[:2]
                warnings = warnings + [f'bare " inside the value, repaired to {opening}…{closing}']
            if errors:
                rejects[key] = errors
                continue
            if warnings:
                warns[key] = warnings
            record = {"en": en, lang_field: localize_quotes(localize_numbers(en, value, language), language)}
            if key != base:
                record["base"] = base
            tm[key] = record
            accepted += 1
        extra = sorted(set(output) - set(expected))
        report[chunk_id] = {"accepted": accepted, "rejected": rejects, "warnings": warns, "unexpected_keys": extra}
        totals.update(accepted=accepted, rejected=len(rejects), warnings=len(warns))
        print(f"{chunk_id}: {accepted} accepted, {len(rejects)} rejected, {len(warns)} warnings"
              + (f", {len(extra)} unexpected keys" if extra else ""))
    save_tm(tm, entries, language)
    with open(os.path.join(work, "merge_report.json"), "w", encoding="utf-8") as fh:
        json.dump(report, fh, ensure_ascii=False, indent=1)
    print(f"Total: {totals['accepted']} accepted, {totals['rejected']} rejected, "
          f"{totals['warnings']} warnings. Report: {os.path.relpath(os.path.join(work, 'merge_report.json'), REPO_ROOT)}")
    return 1 if totals["rejected"] else 0


AGENT_PROMPT = """You are translating one chunk of a Victoria 3 mod's localization from English into {language_title}.

Files (absolute paths):
- Instructions, read in full first: {brief}{more}
- Your chunk: {chunk} (a glossary header, then {lines} lines to translate{content}{updates}{templates})
- Write output to: {out}/ as {cid}.01.txt, {cid}.02.txt, … with at most {part} lines each.

Rules that override anything else:
- Write only inside the output folder. Don't edit, create or delete any other file, and don't run git or any script outside the output folder.
- Every output line has the form ` key:0 "translated value"`, with the same key as the input. No other text, no comments.
- Keep the markup exactly as BRIEF.md says; a script rejects any line whose markup differs.
- Work efficiently. Read the brief and the chunk once (the Read tool returns 2,000 lines at a time), then translate and write one part file at a time, keeping your reasoning before each write short: a single response over 64,000 output tokens fails the whole run. Do at most one quick check of your own output at the end. A merge script re-checks every line, so there's no need for repeated verification passes.

When done, write a short report (under 200 words) to {out}/{cid}.report.md, then reply with the same report: how many lines you wrote, any terms you coined that the glossary didn't cover (English → {language_title}), and any lines you were unsure about."""


def cmd_prompt(args) -> int:
    """Print the standard agent prompt for each chunk id given."""
    _committed, work = language_dirs(args.language)
    more = ""
    if _companion is not None:
        more = "\n- What is particular to this companion mod, read next: " + os.path.join(
            REPO_ROOT, "companions", _companion, "i18n", "BRIEF.md")
    with open(os.path.join(work, "manifest.json"), encoding="utf-8") as fh:
        manifest = json.load(fh)
    for cid in args.chunks:
        info = manifest[cid]
        if "examples" in info:
            print(f"{cid}: template copies, written by `expand`, not an agent\n")
            continue
        words_per_line = info["words"] / max(1, len(info["keys"]))
        events = any("." in k for k in info["keys"])
        # Long event prose fills a response fast; short labels don't.
        part = 100 if events or words_per_line > 15 else 200
        print(AGENT_PROMPT.format(
            language_title=args.language.replace("_", " ").title(),
            brief=os.path.join(REPO_ROOT, "i18n", args.language, "BRIEF.md"),
            more=more,
            chunk=os.path.join(work, "chunks", cid + ".txt"),
            lines=len(info["keys"]) + len(country_forms(args.language)) * len(info.get("country_names", [])),
            content=", mostly event text" if events else "",
            updates=(f"; {len(info['previous'])} of them update an existing translation, see BRIEF.md § Updated lines"
                     if info.get("previous") else ""),
            templates=(f"; {len(info['templates'])} of them are templates a script copies to other lines,"
                       " see BRIEF.md § Template lines" if info.get("templates") else ""),
            out=os.path.join(work, "out"),
            cid=cid,
            part=part,
        ))
        print()
    return 0


# Russian inflects a short noun in its last letter (силы, сил; игра, игру), so
# a four-letter stem would miss the other cases.
MIN_STEM = {"ru": 3}
# Chinese and Japanese don't inflect nouns, and \w+ reads a whole clause as
# one word: their renderings must appear as written. Korean attaches its
# particles after an unchanged noun, so it is checked the same way.
UNINFLECTED = {"zh", "ja", "ko"}


def load_accepted(language: str) -> dict[str, dict[str, str]]:
    """`i18n/<language>/terms_accepted.json`: key -> {English term: why}, the
    lines check-terms flags whose rendering a review kept on purpose (the
    term used as ordinary prose, a treaty's official name). Without it, each
    pass reviews them again and `prepare-fixes` would force the term on them."""
    path = os.path.join(language_dirs(language)[0], "terms_accepted.json")
    if not os.path.exists(path):
        return {}
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def term_mismatches(tm: dict[str, dict], terms: dict[str, str], field: str,
                    accepted: dict[str, dict[str, str]] | None = None) -> list[tuple[str, str, str]]:
    """(key, English term, expected rendering) for each translated line whose
    English uses a listed term but whose translation lacks that rendering.
    Inflection is allowed: each word of the rendering need only appear by its
    stem (all but its last three letters, at least four; three in Russian).
    Chinese renderings must appear whole. A (key, term) in `accepted` is left
    out."""
    accepted = accepted or {}
    def fold(text: str) -> str:
        return text.casefold().replace("ё", "е")  # Russian writes е for ё at will

    shortest = MIN_STEM.get(field, 4)
    out = []
    for en_term, rendering in terms.items():
        if field in UNINFLECTED:
            stems = [fold(w) for w in rendering.split()]
        else:
            stems = [fold(w[: max(shortest, len(w) - 3)]) for w in re.findall(r"\w+", rendering) if len(w) >= 4]
        for key, record in tm.items():
            if "base" in record or en_term in accepted.get(key, {}) or not _mentions(en_term, record["en"]):
                continue
            text = fold(record[field])
            if not all(stem in text for stem in stems):
                out.append((key, en_term, rendering))
    return sorted(out)


def cmd_check_terms(args) -> int:
    mismatches = term_mismatches(load_tm(args.language), load_terms(args.language), args.field,
                                 load_accepted(args.language))
    for key, en_term, rendering in mismatches:
        print(f"{key}: {en_term!r} should read {rendering!r}")
    print(f"{len(mismatches)} line(s) render a listed term differently.")
    return 1 if mismatches else 0


FIX_HEADER = """# CORRECTION CHUNK {cid}: each line below is already translated, but one term
# in it must change. For each key, the comment above it gives the current
# translation and what to change. Rewrite the translation with that change,
# inflected to fit, keeping everything else (wording, markup) as it is. Write
# every key, in the same ` key:0 "…"` format as a normal chunk; the value you
# write replaces the current translation.
"""


def cmd_prepare_fixes(args) -> int:
    """Write a correction chunk: each translated line that check-terms flags
    (and any --key given with --note), with its current translation and the
    change to make. Merged like any chunk."""
    language, lang_field = args.language, args.field
    tm = load_tm(language)
    notes: dict[str, list[str]] = defaultdict(list)
    for key, en_term, rendering in term_mismatches(tm, load_terms(language), lang_field, load_accepted(language)):
        notes[key].append(f"'{en_term}' must read '{rendering}' (inflected as needed)")
    for spec in args.key_note or []:
        key, _, note = spec.partition("=")
        if key in tm:
            notes[key].append(note)
    for spec in args.note or []:
        pattern, _, note = spec.partition("=")
        rx = re.compile(pattern)
        for key, record in tm.items():
            if "base" not in record and rx.search(record[lang_field]):
                notes[key].append(note)
    if not notes:
        print("Nothing to fix.")
        return 0
    work = language_dirs(language)[1]
    manifest_path = os.path.join(work, "manifest.json")
    with open(manifest_path, encoding="utf-8") as fh:
        manifest = json.load(fh)
    cid = f"f-{1 + sum(1 for c in manifest if c.startswith('f-')):03d}"
    lines = [FIX_HEADER.format(cid=cid).rstrip(), "# === LINES ==="]
    for key in sorted(notes):
        record = tm[key]
        lines.append(f"# CURRENT: {record[lang_field]}")
        lines.append("# CHANGE:  " + "; ".join(dict.fromkeys(notes[key])))
        lines.append(_loc_line(key, record["en"]))
    path = os.path.join(work, "chunks", cid + ".txt")
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines) + "\n")
    manifest[cid] = {"keys": {k: tm[k]["en"] for k in sorted(notes)}, "country_names": [],
                     "words": sum(word_count(tm[k]["en"]) for k in notes)}
    with open(manifest_path, "w", encoding="utf-8") as fh:
        json.dump(manifest, fh, indent=1)
    print(f"{cid}: {len(notes)} lines to correct -> {os.path.relpath(path, REPO_ROOT)}")
    return 0


def respelled_keys(tm: dict[str, dict], entries: list[Entry]) -> list[str]:
    """Translated keys whose English has since changed only from British to
    American spelling, as scripts/analysis/check_loc_spelling.py sweeps it
    (Licence to License). Their translation still fits the new English."""
    current = {e.key: e.en for e in entries}
    out = []
    for key, record in tm.items():
        en = current.get(record.get("base", key))
        if en is not None and record["en"] != en and americanize_value(record["en"])[0] == en:
            out.append(key)
    return sorted(out)


def cmd_respell(args) -> int:
    """Point each spelling-only stale record (country forms included) at the
    current English, keeping its translation. Without this, `prepare` offers
    every line an American-spelling sweep touched to an agent again."""
    entries = load_english()
    current = {e.key: e.en for e in entries}
    tm = load_tm(args.language)
    keys = respelled_keys(tm, entries)
    for key in keys:
        tm[key]["en"] = current[tm[key].get("base", key)]
    save_tm(tm, entries, args.language)
    print(f"{len(keys)} translation(s) re-pointed at their American-spelled English.")
    return 0


def cmd_status(args) -> int:
    entries = load_english()
    state = classify(entries, load_tm(args.language))
    for name in ("translated", "stale_minor", "stale_major", "missing", "skip"):
        group = state[name]
        print(f"{name:12} {len(group):6} keys {sum(word_count(e.en) for e in group):8} words")
    return 0


def cmd_outdated(args) -> int:
    """List each key whose translation is missing or was made from an earlier
    English, with what the build ships for it meanwhile. Exit code 1 if any."""
    entries = load_english()
    tm = load_tm(args.language)
    state = classify(entries, tm)
    ships = {"stale_major": "changed, ships English", "stale_minor": "changed slightly, ships the old translation",
             "missing": "not translated, ships English"}
    count = 0
    for name, what in ships.items():
        for entry in state[name]:
            count += 1
            print(f"{entry.file} {entry.key}: {what}")
            if name != "missing":
                print(f"    was: {tm[entry.key]['en']}\n    now: {entry.en}")
    print(f"{args.language}: {count} translation(s) to make or redo.")
    return 1 if count else 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--companion", metavar="NAME", help="translate companions/NAME instead of the main mod")
    parser.add_argument("--language", default="german")
    parser.add_argument("--field", help="TM field holding the translation (default: TM_FIELDS)")
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("prepare")
    p.add_argument("--set", choices=("names", "all"), default="all")
    p.add_argument("--files", nargs="*", help="only English files whose name starts with one of these")
    p.add_argument("--limit", type=int, help="write at most this many chunks")
    p.add_argument("--chunk-words", type=int, default=DEFAULT_CHUNK_WORDS)
    p.add_argument("--max-keys", type=int, default=DEFAULT_MAX_KEYS,
                   help="also end a chunk at this many keys (label-heavy files)")
    p.add_argument("--no-vanilla", action="store_true", help="skip the vanilla glossary (no game install)")
    p.add_argument("--templates", nargs="+", metavar="PREFIX",
                   help="for English files whose name starts with one of these (generated files that repeat line "
                        "templates), offer one example per template; `expand` writes the other copies")
    m = sub.add_parser("merge")
    m.add_argument("chunks", nargs="*")
    ex = sub.add_parser("expand", help="write template copies (x-NNN) from their examples' merged translations")
    ex.add_argument("chunks", nargs="*")
    sub.add_parser("status")
    sub.add_parser("outdated", help="list the keys whose English changed since their translation, or that have none")
    sub.add_parser("respell", help="keep translations whose English changed only to American spelling")
    rf = sub.add_parser("refresh", help="rebuild unstarted chunks' glossaries from the manifest")
    rf.add_argument("chunks", nargs="+")
    rf.add_argument("--no-vanilla", action="store_true", help="skip the vanilla glossary (no game install)")
    pf = sub.add_parser("prepare-fixes", help="write a correction chunk for check-terms mismatches")
    pf.add_argument("--note", action="append", metavar="REGEX=NOTE",
                    help="also correct translations matching REGEX, with this instruction")
    pf.add_argument("--key-note", action="append", metavar="KEY=NOTE",
                    help="also correct this key, with this instruction")
    sub.add_parser("check-terms", help="list translated lines that render a terms.json term differently")
    pr = sub.add_parser("prompt", help="print the standard agent prompt for chunks")
    pr.add_argument("chunks", nargs="+")
    args = parser.parse_args(argv)
    args.field = args.field or tm_field(args.language)
    command = {"prepare": cmd_prepare, "merge": cmd_merge, "status": cmd_status, "outdated": cmd_outdated,
               "expand": cmd_expand, "prompt": cmd_prompt, "check-terms": cmd_check_terms, "refresh": cmd_refresh,
               "prepare-fixes": cmd_prepare_fixes, "respell": cmd_respell}[args.command]
    try:
        with companion(args.companion):
            return command(args)
    except ValueError as exc:
        if args.companion is None:
            raise
        parser.error(str(exc))


if __name__ == "__main__":
    raise SystemExit(main())
