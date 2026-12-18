#!/usr/bin/env python3
"""Lint in-game text against docs/guides/loc_style_guide.md, as a ratchet.

    python3 scripts/analysis/check_loc_style.py            # list every finding
    python3 scripts/analysis/check_loc_style.py --check    # fail on a NEW one
    python3 scripts/analysis/check_loc_style.py --update   # rewrite the baseline
    python3 scripts/analysis/check_loc_style.py --key banking_cycle_events.3.d
    python3 scripts/analysis/check_loc_style.py --report   # the report-only rules' hits, every key

It checks what a word list can check: stock metaphors, verdict words, the
machine-writing words and phrases the player guide's lint already bans (shared
from check_player_guide_style.py), " - " used as a dash, and a text that ends in
an ellipsis or a line break, and a technology description that lists what the
technology unlocks (the technology panel lists that itself). In rules text (every
key except an event's title, description and flavor) it also fails "but" meaning
"except" and a figure given by its relation to another ("as much lower", "half
again", "cuts 50% more"), which a player reading a tooltip misreads (the
play-test notes of 2026-12-03, U5), and, in text that explains a rule, a
sentence that opens on a bare word or list before its subject ("Moderate or
Militant, it rallies"; the owner's note of 2026-12-04, which
docs/guides/tooltip_style_guide.md answers). The judgment in the guides (is this
sentence particular, could a game make it false, does it end on a kicker) is not
here and cannot be.

Three more fail on a concept's shape and on a figure's spelling (the owner's note of 2026-12-08, after
concept_te_pa_pv_entr_desc passed every rule above): a concept of more than 60 words in one block
(`wall-of-text`), one that opens on a fragment and a colon (`colon-opener`: "What an actor's privileges have
built: ..."), and a fraction written as a word ("a quarter of", "a third more": write 25%, 33%; only half and
double stay words). Vanilla has next to none of them (docs/guides/tooltip_style_guide.md gives the rates).

Four more rules never fail (REPORT_RULES: a long sentence, a semicolon, a pile of
conjunctions or of pronouns in one sentence, each rare in vanilla's tooltips):
`--check` lists their hits on the text a branch changed under "worth a look",
and `--report` lists them all.

The mod's older text has several hundred findings, and rewriting them is its
own work (#1539). So `--check` compares with a baseline,
scripts/analysis/loc_style_baseline.txt, one `rule<TAB>key` per line:

* a finding not in the baseline fails: new text meets the guide;
* a baseline line whose finding is gone fails too, with the fix
  (`--update`), so the baseline only ever shrinks and a fixed line cannot
  quietly regress.

An intended use takes a comment trailing on the loc line:

    my_key:0 "A robust hull." # REVIEWED 2026-11-09 (loc_style): the ship class's name

Scope: localization/english/te_*_l_english.yml, without the generated files,
te_unused and developer test-bench keys. Needs no game and no server.
"""
from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
from collections import Counter
from functools import lru_cache
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT))
sys.path.insert(0, str(REPO_ROOT / "scripts" / "analysis"))

import vale_rules  # noqa: E402
from check_player_guide_style import AI_PHRASES, AI_WORDS, _NEG_PARALLEL  # noqa: E402
from loc_corpus import _SKIP_KEY, Text, chain_of, kind_of, loc_files, prose, sentences, words  # noqa: E402
from mod_state import split_loc_line  # noqa: E402

LOC_DIR = REPO_ROOT / "localization" / "english"
BASELINE = REPO_ROOT / "scripts" / "analysis" / "loc_style_baseline.txt"

# Words the player guide bans that are ordinary in the game's own vocabulary.
GAME_WORDS = {
    r"key", r"realms?", r"journeys?", r"diverse", r"valuable", r"landscapes?", r"enduring",
    # Human enhancement is a subject of the mod's late eras, and of its laws' names.
    r"enhanc(?:e|es|ed|ing|ement)",
}

STOCK_METAPHORS = [
    r"mountains? of", r"a flood of", r"floods? of", r"a wave of", r"a tide of", r"a sea of",
    r"gr(?:inds?|ound|inding) to a (?:near-)?halt", r"plant(?:s|ed|ing)? the seeds?", r"sow(?:s|ed|ing)? the seeds?",
    r"double-edged sword", r"ticking (?:clock|time bomb)", r"shock ?waves?", r"hangs? in the balance",
    r"a new dawn", r"winds? of change", r"tip of the iceberg", r"perfect storm", r"house of cards",
    r"powder keg", r"at a crossroads", r"turning point", r"uncharted (?:waters|territory)",
    r"razor'?s edge", r"knife'?s edge", r"the dust settles?", r"tighten(?:s|ed|ing)? its grip",
    r"fan(?:s|ned|ning)? the flames", r"add(?:s|ed|ing)? fuel to the fire", r"a race against time",
    r"in the blink of an eye", r"only time will tell", r"the stage is set", r"wake-up call",
    r"starv(?:e|es|ed|ing) for", r"lifeblood", r"beating heart", r"the fabric of",
]

VERDICT_WORDS = [
    r"devastating(?:ly)?", r"harrowing", r"staggering(?:ly)?", r"unprecedented", r"sophisticated",
    r"miraculous(?:ly)?", r"fundamentally", r"enormous(?:ly)?", r"immense(?:ly)?", r"catastrophic(?:ally)?",
    r"shocking(?:ly)?", r"stunning(?:ly)?", r"dramatic(?:ally)?", r"remarkabl[ey]", r"incredibl[ey]",
    r"truly", r"utterly", r"deeply", r"vastly",
]


def _alternation(patterns) -> re.Pattern:
    return re.compile(r"\b(?:" + "|".join(patterns) + r")\b", re.IGNORECASE)


RULES = {
    "stock-metaphor": "a stock metaphor: say the particular thing instead",
    "verdict-word": "a verdict word: give the fact that would make a reader think it",
    "ai-word": "an inflated word (player guide STYLE.md's list): say what the thing does",
    "ai-phrase": "a machine-writing phrase (player guide STYLE.md's list)",
    "neg-parallel": "'not just X but Y': state Y",
    "spaced-hyphen": "' - ' used as a dash: use a comma, a colon or a new sentence",
    "ellipsis-end": "the text ends in an ellipsis (news-headline notifications excepted)",
    "trailing-newline": "the text ends in \\n",
    "tech-unlocks": "a technology description lists what it unlocks: the panel shows that; keep the description to the world",
    "but-except": "'but' meaning 'except' in rules text ('every ceiling but a cartel's'): write 'except', which can't "
                  "be read as a contrast",
    "relative-figure": "a figure given by its relation to another in rules text ('as much lower', 'half again', "
                       "'cuts 50% more', '5% more of it'): give the figure ('20 lower', '50% faster', 'reduced by half')",
    "fronted-fragment": "a sentence in rules text opens on a bare word or list before its subject ('Moderate or Militant, "
                        "it rallies'): give the condition a verb and name the subject ('When at Moderate or Militant, "
                        "the organization rallies')",
    "wall-of-text": "a concept of more than 60 words in one block: open with what it is, then split it into a "
                    "sentence or two of formula, a list of effects under a lead-in that ends in a colon, and a "
                    "threshold (tooltip_style_guide.md § 'A concept's layout')",
    "colon-opener": "a concept that opens on a fragment and a colon ('What an actor's privileges have built: ...'): "
                    "open with 'X is' or 'X measures' and a full sentence",
    "spelled-fraction": "a fraction written as a word ('a quarter of', 'a third more'): write the figure (25%, 33%); "
                        "only half and double stay words",
}

# Rules that never fail. Each is a habit vanilla's rules text almost never has, but a sentence may have it for a
# reason, so it asks for a second read: `--check` (outside CI) and preflight list its hits on the text a branch
# changed, under "worth a look", and `--report` lists every hit. Rates and rules: docs/guides/tooltip_style_guide.md.
LONG_SENTENCE_WORDS = 35   # vanilla: no tooltip sentence over 35 words, and 4 of 1,842 concept sentences
CONJUNCTION_PILEUP = 5     # vanilla: no tooltip sentence with 5 conjunctions, and 8 of 1,842 concept sentences
PRONOUN_PILEUP = 5         # vanilla: no tooltip sentence with 5 of it/its/they/their/them, and 3 concept sentences
REPORT_RULES = {
    "long-sentence": f"a sentence of more than {LONG_SENTENCE_WORDS} words in rules text: split it, one idea a sentence",
    "semicolon": "a semicolon in rules text (vanilla's tooltips and concepts have almost none): use a full stop",
    "conjunction-pileup": f"{CONJUNCTION_PILEUP} or more conjunctions in one sentence of rules text: split it",
    "pronoun-pileup": f"{PRONOUN_PILEUP} or more of it/its/they/their/them in one sentence of rules text: name the "
                      "subject ('the organization', 'the firm')",
}
_CONJUNCTIONS = frozenset({"and", "or", "but", "while", "which", "so", "unless", "until", "whose", "where", "because",
                           "since", "though", "although", "if", "when", "once"})
_PRONOUNS = frozenset({"it", "its", "they", "their", "them"})

_PATTERNS = {
    "stock-metaphor": [_alternation(STOCK_METAPHORS)],
    "verdict-word": [_alternation(VERDICT_WORDS)],
    "ai-word": [_alternation([w for w in AI_WORDS if w not in GAME_WORDS])],
    "ai-phrase": [_alternation(AI_PHRASES)],
    "neg-parallel": list(_NEG_PARALLEL),
    "spaced-hyphen": [re.compile(r"\w - \w")],
    "ellipsis-end": [re.compile(r"(?:\.\.\.|\u2026)\s*(?:#!)?\s*$")],
    "trailing-newline": [re.compile(r"\\n\s*$")],
}

# Event narrative (a title, a description, flavor) may say "every man but one" or "half again as hard"; rules text,
# which a player plans from, gives the exception and the figure plainly (the play-test notes of 2026-12-03, U5).
_NARRATIVE = ("event_title", "event_desc", "event_flavor")


def _rules_text(key: str, file: str) -> bool:
    return kind_of(key, file) not in _NARRATIVE


def _explaining_text(key: str, file: str, value: str = "") -> bool:
    """Rules text that explains (a tooltip, a concept, a modifier's or a law's description...): not an event option,
    which is the ruler speaking ("Free or not, they must return"), a name (with `value`, a key of four words or
    fewer that no suffix claims) or a technology's description."""
    return kind_of(key, file, value) not in _NARRATIVE + ("event_option", "name", "tech_desc")


_TRANSITION_OPENERS = frozenset({
    "however", "therefore", "thus", "hence", "meanwhile", "instead", "otherwise", "then", "so", "also", "still", "soon",
    "now", "once", "later", "yes", "no", "well", "again", "finally", "first", "second", "third", "next", "besides",
    "nevertheless", "nonetheless", "likewise", "conversely", "here", "there", "today", "moreover", "furthermore",
    "consequently", "accordingly", "indeed", "overall", "afterward", "afterwards", "eventually", "meantime", "together",
    "abroad", "elsewhere", "altogether", "anyway", "regardless", "yet", "too",
})
# A word of the opener may be formatted, "#b Vetoed#!", which prose() makes "X Vetoed X".
_OPENER_WORD = r"(?:X [\w'-]+ X|[\w'-]+)"
_FRONTED = re.compile(
    r"(?:^|(?<=[.!?:] )|(?<=\\n))\s*((?=X [A-Z]|[A-Z])" + _OPENER_WORD + r"(?:(?:,| or| and|, or|, and) "
    + _OPENER_WORD + r")*), (?:it|they|he|she|(?:its|their)\b(?![^,.;:]{1,60}, (?:is|are|was|were)\b))\b")


class _FrontedFragment:
    """Searched on prose with its markup tokens' spacing closed up ("#b Armed#!, it" is " X Armed X , it")."""

    @staticmethod
    def search(text: str):
        flat = re.sub(r"\s+([,.;:])", r"\1", re.sub(r"\s+", " ", text))
        for match in _FRONTED.finditer(flat):
            opener = match.group(1)
            core = [w.lower() for w in re.sub(r"\bX\b", " ", opener).split()]
            listed = re.search(r",| or | and ", f" {opener} ")
            if not listed and (not core or core[0] in _TRANSITION_OPENERS or core[0].endswith("ly")):
                continue  # a spliced name, or one transition word or adverb: "Otherwise, it", "Politically, they"
            return match
        return None


class _Hit:
    """A match-like result (`group`) for the rules below, which a regex can't express."""

    def __init__(self, text: str):
        self._text = text

    def group(self, _n: int = 0) -> str:
        return self._text


# The concept rules of 2026-12-08 (docs/guides/tooltip_style_guide.md § "A concept's layout"). Each has a
# vanilla rate beside it; test_check_loc_style.py holds the rates down, so a threshold cannot drift from vanilla.
WALL_OF_TEXT_WORDS = 60    # vanilla: 12 of 627 concepts run longer in one block (1.9%), 2 over 70 words, none over 80
COLON_OPENER_WORDS = 12    # vanilla: 0 of 627 concepts open on a fragment and a colon within this many words


class _WallOfText:
    """A concept of more than WALL_OF_TEXT_WORDS words with no line break: no formula, list or threshold to find."""

    @staticmethod
    def search(text: str):
        count = len(words(text))
        if count > WALL_OF_TEXT_WORDS and "\\n" not in text:
            return _Hit(f"{count} words in one block")
        return None


_INTERROGATIVE = re.compile(r"^\W*(?:what|how|who|where|which|when|why)\b", re.IGNORECASE)
# A clause before the colon ("Hold is a firm's share of what its home market consumes:") is a sentence that
# runs on, not a headless fragment; so is a lead-in to a list ("depends on two main factors:").
_FINITE = re.compile(r"\b(?:is|are|was|were|has|have|had|means|measures|gives|makes|can|may|must|will|does|do|"
                     r"depends?|includes?|consists?|moves?)\b", re.IGNORECASE)
_LEAD_IN = re.compile(r"\b(?:following|these|those|two|three|four|five|six|both|main|factors?|conditions?|areas?|ways|"
                      r"types|kinds|reasons|steps|stages|components?|parts?|effects?|things)\b", re.IGNORECASE)


class _ColonOpener:
    """A concept whose first sentence is a fragment with a colon near its start, "What an actor's privileges have
    built: each one's weight ...", "The yearly interest on your government's debt: the market yield ...". It passes
    when the colon ends the line (a list follows), when the words before it hold a verb ("Hold is a firm's share of
    what its home market consumes: ...") or lead in to a list, unless the sentence opens on What, How, Who ...
    (a question's answer: "What your currency is worth to foreigners, in real terms: ...")."""

    @staticmethod
    def search(text: str):
        found = sentences(text)
        if not found or ":" not in " ".join(found[0].split()[:COLON_OPENER_WORDS]):
            return None
        first_line = re.sub(r"(?:\s*X)+\s*$", "", text.split("\\n")[0]).rstrip()   # `:#!` leaves a markup token
        if first_line.endswith(":"):
            return None
        before = found[0].split(":")[0]
        if _INTERROGATIVE.search(before) or not (_FINITE.search(before) or _LEAD_IN.search(before)):
            return _Hit(found[0][:80].strip())
        return None


def _is_concept(key: str, file: str) -> bool:
    return kind_of(key, file) == "concept_desc"


# A fraction as a word. "a quarter" alone is a quarter of the year, so the pattern wants what a fraction takes after
# it ("of", "more", "as much") and leaves "two quarters" (the firm's quarters) alone.
_FRACTION = r"(?:quarter|third|fifth|sixth|seventh|eighth|ninth|tenth|twelfth|twentieth)"
_FRACTION_PLURAL = r"(?:thirds|fifths|sixths|sevenths|eighths|ninths|tenths|twelfths|twentieths)"
_SPELLED_FRACTION = re.compile(
    r"\b(?:(?:a|one|two|three|four|five)\s+" + _FRACTION + r"s?\s+"
    r"(?:more|less|higher|lower|faster|slower|harder|longer|shorter|fewer|larger|smaller|of|as\s+(?:much|many|fast|hard|long))\b"
    r"|(?:two|three|four|five|six|seven|eight|nine)\s+" + _FRACTION_PLURAL + r"\b)", re.IGNORECASE)

# Rules that hold for one kind of key only: rule -> (loc file, or None for any, key test (key, file), pattern).
_SCOPED = {
    "tech-unlocks": ("te_technologies_l_english.yml", lambda key, file: key.endswith("_desc"),
                     re.compile(r"(?:^|(?<=[.!?:]\s))Unlocks\b[^.]*")),
    # "Every ceiling but a cartel's", "the ceiling of each of its holdings but a cartel", "its ceilings but a
    # cartel's": a quantifier, then "but" and a noun, or "but a <noun>'s".
    "but-except": (None, _rules_text,
                   re.compile(r"\b(?:every|each)\s[^.;:,()]{1,60}?\sbut\s(?:a|an|its|the|one)\s"
                              r"|\bbut (?:a|an) [\w-]+'s\b", re.IGNORECASE)),
    # "ceilings as much lower", "grow half again as fast", "half as much again", "a fifth again", "as many more",
    # "cuts 50% more" (more than what?), "adds 5% more of it". A markup token (X) may sit around the figure.
    "relative-figure": (None, _rules_text,
                        re.compile(r"\bas (?:much|many) (?:higher|lower|more|less|fewer|larger|smaller|faster|slower)\b"
                                   r"|\b(?:(?:half|a third|a quarter|a fifth|a tenth|\d+(?:\.\d+)?\s?%)\s+"
                                   r"(?:as (?:much|many)\s+)?|as (?:much|many)\s+)again\b"
                                   r"|\b(?:cut|reduc|lower|rais|increas|decreas|add)(?:s|es|e|ed|ing)?\s+(?:X\s+)?"
                                   r"\d+(?:\.\d+)?\s?%\s*(?:X\s+)?(?:more|less|fewer)\b"
                                   r"|\b\d+(?:\.\d+)?\s?%\s*(?:X\s+)?(?:more|less|fewer) of (?:it|them|this|that)\b",
                                   re.IGNORECASE)),
    # "Moderate or Militant, it rallies", "Armed, it attacks", "Broken, its Favor falls": a sentence that opens on a
    # bare adjective, participle or list of them, then a comma and a pronoun subject. An adverb ("Politically, it"),
    # a transition word ("Otherwise, it") and an appositive ("Reach, its freedom from the world price, is") pass.
    "fronted-fragment": (None, _explaining_text, _FrontedFragment()),
    "wall-of-text": (None, _is_concept, _WallOfText()),
    "colon-opener": (None, _is_concept, _ColonOpener()),
    # "a quarter of the firm's earnings", "a third more", "two thirds of": write 25%, 33%, 67%. Only half and double
    # stay words (the owner, 2026-12-08). Vanilla: 1 text in 100,972.
    "spelled-fraction": (None, _rules_text, _SPELLED_FRACTION),
}


def report_hits(key: str, value: str, file: str) -> list:
    """[(rule, matched)] of the report-only rules (REPORT_RULES) for one loc value, in text that explains a rule."""
    if not _explaining_text(key, file, value):
        return []
    text = prose(value)
    found = []
    if ";" in text:
        found.append(("semicolon", text[max(0, text.index(";") - 30):text.index(";") + 1].strip()))
    for rule, test in (("long-sentence", lambda ws: len(ws) > LONG_SENTENCE_WORDS),
                       ("conjunction-pileup", lambda ws: sum(w in _CONJUNCTIONS for w in ws) >= CONJUNCTION_PILEUP),
                       ("pronoun-pileup", lambda ws: sum(w in _PRONOUNS for w in ws) >= PRONOUN_PILEUP)):
        for sentence in sentences(text):
            if test(words(sentence)):
                found.append((rule, sentence[:80].strip()))
                break
    return found

_REVIEWED = re.compile(r"#\s*REVIEWED\s+\d{4}-\d{2}-\d{2}\s*\(loc_style(?::\s*([^)]*))?\)\s*:\s*\S")


def reviewed_for(trailing: str, rule: str) -> bool:
    """`# REVIEWED YYYY-MM-DD (loc_style): why` after a loc line excuses every finding on it; one that names
    rules, `(loc_style: ai-word, vale:AiTells.Dash)`, excuses only those (the nightly review rules on one
    rule at a time, and must not clear the line's other findings)."""
    match = _REVIEWED.search(trailing)
    if not match:
        return False
    return match.group(1) is None or rule in {r.strip() for r in match.group(1).split(",")}
_HEADLINE_PREFIX = "notification_headlines_"
# prose(), loc_files() and the key filter live in loc_corpus.py, which every style tool reads text through.


def lint_value(value: str) -> list:
    """[(rule, matched text)] for one loc value."""
    text = prose(value)
    found = []
    for rule, patterns in _PATTERNS.items():
        # The two end-of-text rules read the raw value: markup stripping would hide a final \n.
        subject = value if rule in ("ellipsis-end", "trailing-newline") else text
        for pattern in patterns:
            match = pattern.search(subject)
            if match:
                found.append((rule, match.group(0).strip()))
                break
    return found


# --- the vendored Vale rules (scripts/analysis/loc_style_rules.json) ------------------------
# A `gate` rule is a rule like the ones above: same baseline, same # REVIEWED comment, reported
# as `vale:<package>.<rule>`. A `report` rule never fails: --check lists its hits on the keys a
# branch changed, as "worth a look", outside CI. Design: docs/superpowers/specs/2026-12-01-loc-ai-tells-design.md.

VALE_PREFIX = "vale:"


@lru_cache(maxsize=None)
def _vendored() -> dict:
    return vale_rules.load_all()[0]


def vale_rules_in(state: str, table: dict | None = None) -> list:
    """[(name, Rule, table entry)] of the vendored rules the table puts in `state`."""
    table = table if table is not None else vale_rules.load_table()
    rules = _vendored()
    return [(name, rules[name], entry) for name, entry in sorted(table["rules"].items())
            if entry["state"] == state and name in rules]


def describe(rule: str) -> str:
    if rule in RULES:
        return RULES[rule]
    if rule in REPORT_RULES:
        return REPORT_RULES[rule] + " (report only)"
    vendored = _vendored().get(rule[len(VALE_PREFIX):])
    message = vendored.message.replace("'%s'", "").replace("%s", "").strip() if vendored else ""
    return f"{message} (vendored Vale rule; scripts/analysis/loc_style_rules.json)"


def _lines(path: Path):
    """(key, value, trailing, line number) for each loc line of a file."""
    with open(path, encoding="utf-8-sig") as fh:
        for number, line in enumerate(fh, 1):
            parsed = split_loc_line(line)
            if parsed and not _SKIP_KEY.match(parsed[0]):
                yield (*parsed, number)


def _vale_hits(active: list, key: str, value: str, file: str, number: int, trailing: str) -> list:
    text = Text(key, value, prose(value), kind_of(key, file, value), chain_of(key, file), file, number, trailing)
    out = []
    for name, rule, entry in active:
        hits = vale_rules.find_in_text(rule, entry, text)
        if hits:
            out.append((VALE_PREFIX + name, hits[0].text.strip()))
    return out


def scan(loc_dir=LOC_DIR, table: dict | None = None):
    """[(rule, key, matched, file name, line number)], reviewed lines left out."""
    findings = []
    gates = vale_rules_in("gate", table)
    for path in loc_files(loc_dir):
        for key, value, trailing, number in _lines(path):
            line = []
            for rule, matched in lint_value(value):
                if rule == "ellipsis-end" and key.startswith(_HEADLINE_PREFIX):
                    continue  # a news headline trails off, as the base game's do
                line.append((rule, key, matched, path.name, number))
            for rule, (name, wants_key, pattern) in _SCOPED.items():
                match = name in (None, path.name) and wants_key(key, path.name) and pattern.search(prose(value))
                if match:
                    line.append((rule, key, match.group(0).strip(), path.name, number))
            for rule, matched in _vale_hits(gates, key, value, path.name, number, trailing):
                line.append((rule, key, matched, path.name, number))
            findings += [f for f in line if not reviewed_for(trailing, f[0])]
    return findings


def _git(cwd, *args) -> str | None:
    try:
        done = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, encoding="utf-8")
    except OSError:
        return None
    return done.stdout if done.returncode == 0 else None


def changed_keys(base: str = "origin/main", loc_dir=LOC_DIR) -> set | None:
    """Keys whose value differs from the merge base with `base` (a new key counts),
    read from the working tree. None when there is no git or no merge base."""
    top = _git(loc_dir, "rev-parse", "--show-toplevel")
    merge_base = _git(loc_dir, "merge-base", "HEAD", base) if top else None
    if not merge_base:
        return None
    top, merge_base = Path(top.strip()).resolve(), merge_base.strip()
    changed = set()
    for path in loc_files(loc_dir):
        rel = path.resolve().relative_to(top).as_posix()
        old_text = _git(top, "show", f"{merge_base}:{rel}") or ""
        old = {}
        for line in old_text.splitlines():
            parsed = split_loc_line(line)
            if parsed:
                old[parsed[0]] = parsed[1]
        changed |= {key for key, value, _, _ in _lines(path) if old.get(key) != value}
    return changed


def worth_a_look(keys: set | None, loc_dir=LOC_DIR, table: dict | None = None) -> list:
    """The report-only rules' hits on these keys (every key, for None): the native REPORT_RULES and the Vale rules
    the table puts at `report`, as (rule, key, matched, file, line)."""
    reports = vale_rules_in("report", table)
    out = []
    for path in loc_files(loc_dir):
        for key, value, trailing, number in _lines(path):
            if keys is None or key in keys:
                hits = report_hits(key, value, path.name) + _vale_hits(reports, key, value, path.name, number, trailing)
                for rule, matched in hits:
                    if not reviewed_for(trailing, rule):
                        out.append((rule, key, matched, path.name, number))
    return out


def _print_worth_a_look(base: str, loc_dir, table: dict | None) -> None:
    """Never changes the exit code: these rules only ask for a second look."""
    try:
        keys = changed_keys(base, loc_dir)
        if keys is None:
            print(f"\nworth a look: skipped (no merge base with {base}; fetch it to see report-only hits)")
            return
        hits = worth_a_look(keys, loc_dir, table)
    except Exception as err:  # a note, never a failure
        print(f"\nworth a look: skipped ({type(err).__name__}: {err})")
        return
    if not hits:
        return
    print(f"\nworth a look ({len(hits)}): report-only rules on text this branch changed. Not a failure;")
    print("rewrite where the guide agrees, or leave it.")
    for rule, key, matched, name, number in hits:
        print(f"  {name}:{number}: {key}: {rule}: \"{matched}\"")


def read_baseline(path=BASELINE) -> set:
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except FileNotFoundError:
        return set()
    return {tuple(line.split("\t", 1)) for line in lines if line and not line.startswith("#")}


def write_baseline(pairs, path=BASELINE) -> None:
    header = (
        "# Findings of scripts/analysis/check_loc_style.py that predate the style guide (2026-11-09).\n"
        "# `--check` fails on a finding that is not here, and on a line here whose finding is gone.\n"
        "# Never add a line by hand: fix the text, or review it on its loc line. `--update` rewrites this file.\n"
    )
    body = "".join(f"{rule}\t{key}\n" for rule, key in sorted(pairs))
    path.write_text(header + body, encoding="utf-8", newline="\n")


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="Exit 1 on a finding the baseline lacks, or a stale baseline line.")
    mode.add_argument("--update", action="store_true", help="Rewrite the baseline. It may only shrink, unless --grow.")
    mode.add_argument("--worth-a-look", action="store_true",
                      help="Only the report-only rules' hits on keys this branch changed (preflight shows it as a note).")
    mode.add_argument("--report", action="store_true",
                      help="The report-only rules' hits on every key (a rewrite queue); never fails.")
    parser.add_argument("--grow", action="store_true", help="With --update: allow new findings into the baseline.")
    parser.add_argument("--key", help="Show the findings for keys containing this text.")
    parser.add_argument("--rule", help="Show one rule's findings (a native rule, or vale:<package>.<rule>).")
    parser.add_argument("--base", default="origin/main",
                        help="With --check: the ref whose merge base 'worth a look' compares with.")
    parser.add_argument("--no-worth-a-look", action="store_true",
                        help="With --check: leave out the report-only section (CI leaves it out anyway).")
    parser.add_argument("--loc-dir", type=Path, default=LOC_DIR, help=argparse.SUPPRESS)
    parser.add_argument("--baseline", type=Path, default=BASELINE, help=argparse.SUPPRESS)
    parser.add_argument("--table", type=Path, default=vale_rules.RULES_TABLE, help=argparse.SUPPRESS)
    args = parser.parse_args(argv)

    table = vale_rules.load_table(args.table)
    if args.worth_a_look:
        _print_worth_a_look(args.base, args.loc_dir, table)
        return 0
    if args.report:
        hits = [h for h in worth_a_look(None, args.loc_dir, table)
                if (not args.key or args.key in h[1]) and (not args.rule or args.rule == h[0])]
        for rule, key, matched, name, number in hits:
            print(f"{name}:{number}: {key}: {rule}: \"{matched}\"")
        counts = Counter(h[0] for h in hits)
        print()
        for rule in sorted(counts):
            print(f"{counts[rule]:5}  {rule}: {describe(rule)}")
        print(f"{len(hits):5}  total, in {len({h[1] for h in hits})} keys")
        return 0
    findings = scan(args.loc_dir, table)
    current = {(rule, key) for rule, key, *_ in findings}
    baseline = read_baseline(args.baseline)

    if args.update:
        new = current - baseline
        if new and not args.grow:
            print(f"{len(new)} finding(s) are not in the baseline; --update only shrinks it. Fix them, or review")
            print("them on their loc lines. (--grow admits them: for a new rule, or a first baseline.)")
            return 1
        write_baseline(current, args.baseline)
        print(f"Baseline: {len(current)} line(s) ({len(baseline - current)} removed, {len(new)} added).")
        return 0

    if args.check:
        fresh = [f for f in findings if (f[0], f[1]) not in baseline]
        stale = sorted(baseline - current)
        for rule, key, matched, name, number in fresh:
            print(f"{name}:{number}: {key}: {rule}: \"{matched}\" ({describe(rule)})")
        if fresh:
            print(f"\n{len(fresh)} new style finding(s). Rewrite the text (docs/guides/loc_style_guide.md), or if the")
            print("use is intended add on the loc line:  # REVIEWED YYYY-MM-DD (loc_style: <rule>): why")
        if stale:
            print(f"\n{len(stale)} baseline line(s) no longer match a finding, for example {stale[0][1]} ({stale[0][0]}).")
            print("Run `python3 scripts/analysis/check_loc_style.py --update` and commit the baseline.")
        if not (fresh or stale):
            print(f"OK: no new style findings ({len(current)} older ones in the baseline).")
        if not args.no_worth_a_look and not os.environ.get("CI"):
            _print_worth_a_look(args.base, args.loc_dir, table)
        return 1 if (fresh or stale) else 0

    shown = [f for f in findings
             if (not args.key or args.key in f[1]) and (not args.rule or args.rule == f[0])]
    for rule, key, matched, name, number in shown:
        print(f"{name}:{number}: {key}: {rule}: \"{matched}\"")
    counts = Counter(f[0] for f in shown)
    print()
    for rule in sorted(counts, key=lambda r: (r not in RULES, list(RULES).index(r) if r in RULES else r)):
        print(f"{counts[rule]:5}  {rule}: {describe(rule)}")
    print(f"{len(shown):5}  total, in {len({f[1] for f in shown})} keys")
    return 0


if __name__ == "__main__":
    sys.exit(main())
