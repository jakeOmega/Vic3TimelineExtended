#!/usr/bin/env python3
"""What the mod's English text does far more often than vanilla's: the corpus report.

    python3 scripts/analysis/loc_corpus_tells.py                 # the report, as markdown
    python3 scripts/analysis/loc_corpus_tells.py --json out.json # the findings, for the review queue
    python3 scripts/analysis/loc_corpus_tells.py --keys KEY...    # only findings on these keys (new text)
    python3 scripts/analysis/loc_corpus_tells.py --corpus test_fixtures/loc_ai_tells/rewrite_pairs.json
                                                    # a replay of the text before the November rewrite

Layer 2 of the loc AI-tells screen (docs/superpowers/specs/2026-12-01-loc-ai-tells-design.md).
One text is fine; a habit shows only across many. Each detector compares the mod
with vanilla within the same kind of text (loc_corpus.KINDS) and counts distinct
chains (an event's namespace, else its loc file) as its main signal: a phrase spread
over five systems is a habit, the same phrase within one system is its subject.

It never fails anything. What it finds goes to review (loc_style_queue.py); a
finding judged not to be a problem goes on the allowlist, loc_corpus_allow.txt,
and is shown marked from then on.
"""
from __future__ import annotations

import argparse
import functools
import hashlib
import json
import math
import re
import sys
from collections import Counter, defaultdict
from dataclasses import asdict, dataclass, field
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import loc_corpus as lc  # noqa: E402
from loc_corpus import PROSE_KINDS, Text  # noqa: E402

ALLOWLIST = Path(__file__).resolve().parent / "loc_corpus_allow.txt"

STOPWORDS = frozenset("""
a an the of to in on at by for from with into onto over under about after before and or but nor so yet as
is are was were be been being am has have had do does did will would shall should can could may might must
it its it's this that these those there here we our ours us they their them he his him she her hers i my me
you your not no all any each every some one than then too very just only also more most such what which who
whom whose when where why how if
""".split())

_TOKEN = re.compile(r"[A-Za-z0-9]+(?:['’][A-Za-z]+)?")


@dataclass
class Finding:
    id: str
    detector: str
    pattern: str
    kinds: list[str]
    chains: list[str]
    keys: list[str]
    mod_rate: float        # texts per 1,000 of the kinds it was found in
    vanilla_rate: float
    ratio: float
    score: float
    p: float = 1.0         # chance of this many hits or more if the mod wrote like vanilla (Poisson tail)
    examples: list[str] = field(default_factory=list)
    allowlisted: bool = False
    variants: list[str] = field(default_factory=list)  # overlapping patterns grouped under this one


@dataclass(frozen=True)
class AllowEntry:
    id: str
    detector: str
    pattern: str
    date: str
    why: str


def normalize(pattern: str) -> str:
    return " ".join(pattern.lower().split())


def finding_id(detector: str, pattern: str) -> str:
    return hashlib.sha1(f"{detector}\0{normalize(pattern)}".encode("utf-8")).hexdigest()[:10]


def smoothed_rate(hits: int, total: int) -> float:
    """Per 1,000, with half a hit added so that a phrase vanilla lacks still has a finite ratio."""
    return (hits + 0.5) / (total + 1) * 1000


# A kind vanilla has fewer texts of than this tells nothing about what is normal in it.
MIN_REFERENCE = 50


def poisson_tail(k: int, lam: float) -> float:
    """P(X >= k) for X ~ Poisson(lam)."""
    if k <= 0:
        return 1.0
    if lam <= 0:
        return 0.0
    term = total = math.exp(-lam)
    for i in range(1, k):
        term *= lam / i
        total += term
    return max(0.0, 1.0 - total)


def read_allowlist(path: Path = ALLOWLIST) -> dict[str, AllowEntry]:
    out = {}
    if not Path(path).exists():
        return out
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        parts = [part.strip() for part in (line.split("\t") + [""] * 5)[:5]]
        out[parts[0]] = AllowEntry(*parts)
    return out


# --- text helpers --------------------------------------------------------------------------

@functools.lru_cache(maxsize=None)
def _sentences(prose: str) -> tuple[str, ...]:
    """loc_corpus.sentences, once per text: every detector reads them."""
    return tuple(lc.sentences(prose))


def segments(text: Text) -> list[list[str]]:
    """Lowercased word runs of each sentence, broken at markup: a phrase never spans a data call."""
    out = []
    for sentence in _sentences(text.prose):
        run: list[str] = []
        for token in _TOKEN.findall(lc.unescape(sentence)):
            if token == lc.MARKUP_TOKEN:
                if run:
                    out.append(run)
                run = []
            else:
                run.append(token.lower())
        if run:
            out.append(run)
    return out


def _ngrams(run: list[str], n: int) -> set[str]:
    return {" ".join(run[i:i + n]) for i in range(len(run) - n + 1)}


def _content(words) -> list[str]:
    return [w for w in words if w not in STOPWORDS]


def _prose(texts: list[Text]) -> list[Text]:
    return [t for t in texts if t.kind in PROSE_KINDS]


# Kinds whose short texts name things: entity and concept names, journal labels, and other short labels.
VOCABULARY_KINDS = frozenset({"name", "je_text", "other"})
MAX_NAME_WORDS = 8


class _Vocabulary:
    """The mod's names as content-word sequences, with every run of two words or more inside one, so that
    a pattern is checked by set lookups: thousands of names against every text's opening otherwise cost
    minutes."""

    def __init__(self, names: set[tuple[str, ...]]):
        self.names = names
        self.parts = {name[i:j] for name in names for i in range(len(name)) for j in range(i + 2, len(name) + 1)}
        self._seen: dict[str, bool] = {}

    def covers(self, pattern: str) -> bool:
        """The pattern holds a name's whole content-word sequence ("the strategic reserve again"), or its
        two or more content words are a run inside one ("the civil rights" of "Civil Rights Movement")."""
        if pattern not in self._seen:
            content = tuple(_content(pattern.replace("…", "").split()))
            runs = {content[i:j] for i in range(len(content)) for j in range(i + 2, len(content) + 1)}
            self._seen[pattern] = bool(runs & self.names) or (len(content) >= 2 and content in self.parts)
        return self._seen[pattern]


def _mod_vocabulary(mod: list[Text]) -> _Vocabulary:
    """The mod's own names: each name, journal label or other label of up to MAX_NAME_WORDS words that does
    not end like a sentence, as its content words, when it has two or more. A short option or title is not
    a name ("Hold the line." is the kind of text the report looks for), and a one-word name ("Government")
    is too common a word to hide by."""
    names = set()
    for t in mod:
        if t.kind not in VOCABULARY_KINDS or len(lc.words(t.prose)) > MAX_NAME_WORDS:
            continue
        if lc.unescape(t.prose).rstrip().endswith((".", "!", "?")):
            continue
        content = tuple(_content(w.lower() for w in _TOKEN.findall(lc.unescape(t.prose)) if w != lc.MARKUP_TOKEN))
        if len(content) >= 2:
            names.add(content)
    return _Vocabulary(names)


def _is_vocabulary(pattern: str, vocabulary: _Vocabulary) -> bool:
    return vocabulary.covers(pattern)


# --- the comparison every detector shares ---------------------------------------------------

def _compare(detector: str, pattern: str, hits: list[int], texts: list[Text], vanilla_hits: Counter,
             mod_totals: Counter, vanilla_totals: Counter, *, tail: bool = False) -> Finding:
    """A finding for a pattern the mod texts `hits` (indices into `texts`) show, against vanilla's
    hits by kind. The ratio is the mod's hits over what vanilla's rate predicts for the same kinds."""
    # Only kinds vanilla has enough of to say what is normal there; hits in other kinds are not evidence.
    hits = [i for i in hits if vanilla_totals[texts[i].kind] >= MIN_REFERENCE]
    kinds = Counter(texts[i].kind for i in hits)
    expected = sum(mod_totals[k] * smoothed_rate(vanilla_hits[k], vanilla_totals[k]) / 1000 for k in kinds)
    n_mod = sum(mod_totals[k] for k in kinds)
    n_van = sum(vanilla_totals[k] for k in kinds)
    van = sum(vanilla_hits[k] for k in kinds)
    ratio = len(hits) / expected if expected else 0.0
    chains = sorted({texts[i].chain for i in hits})
    return Finding(
        id=finding_id(detector, pattern), detector=detector, pattern=pattern, kinds=sorted(kinds),
        chains=chains, keys=sorted({texts[i].key for i in hits}),
        mod_rate=round(1000 * len(hits) / n_mod, 2) if n_mod else 0.0,
        vanilla_rate=round(1000 * van / n_van, 2) if n_van else 0.0,
        ratio=round(ratio, 1), score=round(ratio * len(chains), 1),
        p=float(f"{poisson_tail(len(hits), expected):.2g}") if hits else 1.0,
        examples=[_example(texts[i].prose, tail) for i in hits[:3]],
    )


def _example(prose: str, tail: bool = False) -> str:
    """240 characters of a text: its start, or its end for a finding about how texts end."""
    prose = prose.strip()
    if len(prose) <= 240:
        return prose
    return "…" + prose[-240:] if tail else prose[:240] + "…"


# The chance of a false alarm across a whole run: each pattern is held to FAMILY_ALPHA / (patterns tested).
FAMILY_ALPHA = 0.05


def _flagged(f: Finding, vanilla_hits: int, floor_chains: int, min_ratio: float, absent_floor: int,
             alpha: float) -> bool:
    """Spread over enough chains, far above vanilla's rate, and not likely by chance. A pattern vanilla
    never shows needs `absent_floor` chains: its ratio rests on a smoothed guess, and it scores as
    `min_ratio` x 2."""
    if not f.keys or f.ratio < min_ratio or f.p > alpha:
        return False
    if vanilla_hits == 0:
        f.score = round(min_ratio * 2 * len(f.chains), 1)
    return len(f.chains) >= (absent_floor if vanilla_hits == 0 else floor_chains)


MIN_CONTENT_WORDS = 2   # a repeated phrase needs two content words: one is a frame of the register
MIN_LIFT = 3.0          # times more overused than its most overused content word is outside it


def _word_index(texts: list[Text]) -> dict[str, Counter]:
    """word -> kind -> how many texts hold it."""
    index: dict[str, Counter] = defaultdict(Counter)
    for t in texts:
        for w in set(lc.words(t.prose)):
            index[w][t.kind] += 1
    return index


class _Words:
    """Word counts of both corpora, for the test that a pattern is a habit of its own and not its words'.

    A phrase the house repeats only because it writes in a register vanilla does not ("on the first",
    "to the government" in a corpus of dated letters) is no more overused than its content words are.
    The November rewrite's approved text (test_loc_ai_tells_recall.py) is full of such frames."""

    def __init__(self, texts: list[Text], ref: list[Text]):
        self.mod, self.vanilla = _word_index(texts), _word_index(ref)
        self.mod_totals, self.vanilla_totals = Counter(t.kind for t in texts), Counter(t.kind for t in ref)
        self.kind = {t.key: t.kind for t in texts}

    def lift(self, f: Finding) -> float:
        """The pattern's ratio over the highest ratio of its content words outside it (at least 1)."""
        own = Counter(self.kind[k] for k in f.keys)
        worst = 1.0
        for w in _content(f.pattern.replace("…", "").split()):
            hits = sum(max(0, self.mod[w][k] - own[k]) for k in f.kinds)
            expected = sum(self.mod_totals[k] * smoothed_rate(self.vanilla[w][k], self.vanilla_totals[k]) / 1000
                           for k in f.kinds)
            if expected:
                worst = max(worst, hits / expected)
        return f.ratio / worst

    def specific(self, f: Finding, min_content: int = MIN_CONTENT_WORDS) -> bool:
        return len(_content(f.pattern.replace("…", "").split())) >= min_content and self.lift(f) >= MIN_LIFT


def _shared_bigrams(pattern: str) -> set[tuple[str, str]]:
    words = pattern.split(" ")
    return {(a, b) for a, b in zip(words, words[1:]) if a not in STOPWORDS or b not in STOPWORDS}


def _group(findings: list[Finding]) -> list[Finding]:
    """One finding per habit: patterns that share a word pair (one of them a content word) and half
    the keys of the smaller are grouped under the highest-scoring one, which takes every key and chain."""
    parent = list(range(len(findings)))

    def root(i: int) -> int:
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    keys = [set(f.keys) for f in findings]
    pairs = [_shared_bigrams(f.pattern) for f in findings]
    for i in range(len(findings)):
        for j in range(i + 1, len(findings)):
            if pairs[i] & pairs[j] and len(keys[i] & keys[j]) * 2 >= min(len(keys[i]), len(keys[j])):
                parent[root(i)] = root(j)
    groups: dict[int, list[Finding]] = defaultdict(list)
    for i, f in enumerate(findings):
        groups[root(i)].append(f)
    out = []
    for members in groups.values():
        members.sort(key=lambda f: (-f.score, -len(f.keys), f.pattern))
        top = members[0]
        if len(members) > 1:
            top.keys = sorted(set().union(*(m.keys for m in members)))
            top.chains = sorted(set().union(*(m.chains for m in members)))
            top.kinds = sorted(set().union(*(m.kinds for m in members)))
            top.variants = [m.pattern for m in members[1:]]
        out.append(top)
    return out


# --- detectors -----------------------------------------------------------------------------

def detect_phrases(mod: list[Text], vanilla: list[Text], *, n_min=3, n_max=6,
                   floor_chains=3, min_ratio=5.0, absent_floor=4) -> list[Finding]:
    """Word sequences of n_min to n_max words the mod uses across chains far more than vanilla does."""
    vocabulary = _mod_vocabulary(mod)
    texts, ref = _prose(mod), _prose(vanilla)
    runs = [segments(t) for t in texts]
    floor = min(floor_chains, absent_floor)

    def spread(indices) -> int:
        return len({texts[i].chain for i in indices})

    candidates: dict[str, set[int]] = {}
    previous: set[str] | None = None
    for n in range(n_min, n_max + 1):
        occurrences: dict[str, set[int]] = defaultdict(set)
        for i, text_runs in enumerate(runs):
            for run in text_runs:
                for gram in _ngrams(run, n):
                    if previous is None:
                        occurrences[gram].add(i)
                        continue
                    words = gram.split(" ")
                    if " ".join(words[:-1]) in previous and " ".join(words[1:]) in previous:
                        occurrences[gram].add(i)
        kept = {g: idx for g, idx in occurrences.items() if len(idx) >= floor and spread(idx) >= floor}
        if not kept:
            break
        candidates.update(kept)
        previous = set(kept)

    candidates = {g: idx for g, idx in candidates.items()
                  if _content(g.split(" ")) and not _is_vocabulary(g, vocabulary)}
    if not candidates:
        return []

    by_length = defaultdict(set)
    for g in candidates:
        by_length[len(g.split(" "))].add(g)
    vanilla_hits: dict[str, Counter] = defaultdict(Counter)
    for t in ref:
        seen: set[str] = set()
        for run in segments(t):
            for n, grams in by_length.items():
                seen |= _ngrams(run, n) & grams
        for g in seen:
            vanilla_hits[g][t.kind] += 1
    mod_totals, vanilla_totals = Counter(t.kind for t in texts), Counter(t.kind for t in ref)

    alpha = FAMILY_ALPHA / len(candidates)
    words = _Words(texts, ref)
    flagged = []
    for g, idx in candidates.items():
        f = _compare("phrase", g, sorted(idx), texts, vanilla_hits[g], mod_totals, vanilla_totals)
        if _flagged(f, sum(vanilla_hits[g].values()), floor_chains, min_ratio, absent_floor, alpha) \
                and words.specific(f):
            flagged.append(f)
    # A phrase inside a longer flagged one with the same keys is the same habit: keep the longest.
    longest = []
    for f in flagged:
        padded = f" {f.pattern} "
        if not any(o is not f and o.keys == f.keys and padded in f" {o.pattern} " for o in flagged):
            longest.append(f)
    return _group(longest)


def _opening(text: Text, n: int) -> str | None:
    runs = segments(text)
    if runs and len(runs[0]) >= n:
        return " ".join(runs[0][:n])
    return None


def detect_openings(mod: list[Text], vanilla: list[Text], *, n=3, floor_chains=3, min_ratio=5.0,
                    absent_floor=4) -> list[Finding]:
    """The same first n words, across chains, far more often than vanilla opens that way."""
    vocabulary = _mod_vocabulary(mod)
    texts, ref = _prose(mod), _prose(vanilla)
    groups: dict[str, list[int]] = defaultdict(list)
    for i, t in enumerate(texts):
        opening = _opening(t, n)
        if opening and _content(opening.split(" ")) and not _is_vocabulary(opening, vocabulary):
            groups[opening].append(i)
    floor = min(floor_chains, absent_floor)
    groups = {g: idx for g, idx in groups.items() if len({texts[i].chain for i in idx}) >= floor}
    vanilla_hits: dict[str, Counter] = defaultdict(Counter)
    for t in ref:
        opening = _opening(t, n)
        if opening in groups:
            vanilla_hits[opening][t.kind] += 1
    mod_totals, vanilla_totals = Counter(t.kind for t in texts), Counter(t.kind for t in ref)
    alpha = FAMILY_ALPHA / max(1, len(groups))
    words = _Words(texts, ref)
    out = []
    for g, idx in groups.items():
        f = _compare("opening", g, idx, texts, vanilla_hits[g], mod_totals, vanilla_totals)
        # Three words seldom hold two content words ("In the dim"): an opening needs only the lift.
        if _flagged(f, sum(vanilla_hits[g].values()), floor_chains, min_ratio, absent_floor, alpha) \
                and words.specific(f, min_content=1):
            out.append(f)
    return out


# --- chain-level rates ---------------------------------------------------------------------

MIN_CHAIN_TEXTS = 10      # a vanilla chain counts toward the spread of chain rates from this many texts


def _chain_rates(detector: str, mod: list[Text], vanilla: list[Text], has, *, min_ratio: float,
                 floor: int = 3, percentile: float = 95, tail: bool = False) -> list[Finding]:
    """Per chain: the texts for which has(text) is true, against what vanilla's rate for the same kinds
    predicts for that chain. Flagged at `min_ratio` times the prediction, `floor` texts, a chance
    below FAMILY_ALPHA spread over the chains tested, and a share above vanilla's `percentile` chain:
    vanilla's own chains differ more than chance alone would make them (a file of trait blurbs, a
    chain told in letters), so a chain must also stand out among them. The rates are texts per 1,000."""
    v_hits, v_total = Counter(), Counter()
    v_chain_hits, v_chain_total = Counter(), Counter()
    for t in vanilla:
        v_total[t.kind] += 1
        v_chain_total[t.chain] += 1
        if has(t):
            v_hits[t.kind] += 1
            v_chain_hits[t.chain] += 1
    shares = [v_chain_hits[c] / n for c, n in v_chain_total.items() if n >= MIN_CHAIN_TEXTS]
    spread = _percentile(shares, percentile) if len(shares) >= MIN_REFERENCE_CHAINS else 0.0
    members: dict[str, list[Text]] = defaultdict(list)
    for t in mod:
        if v_total[t.kind] >= MIN_REFERENCE:
            members[t.chain].append(t)
    hits = {c: [t for t in ts if has(t)] for c, ts in members.items()}
    tested = [c for c in members if len(hits[c]) >= floor]
    out = []
    for c in tested:
        kinds = Counter(t.kind for t in members[c])
        expected = sum(n * smoothed_rate(v_hits[k], v_total[k]) / 1000 for k, n in kinds.items())
        k, n = len(hits[c]), len(members[c])
        ratio = k / expected if expected else 0.0
        chance = poisson_tail(k, expected)
        if ratio < min_ratio or chance > FAMILY_ALPHA / len(tested) or k / n <= spread:
            continue
        out.append(Finding(
            id=finding_id(detector, c), detector=detector, pattern=c,
            kinds=sorted({t.kind for t in hits[c]}), chains=[c], keys=sorted(t.key for t in hits[c]),
            mod_rate=round(1000 * k / n, 1), vanilla_rate=round(1000 * expected / n, 1),
            ratio=round(ratio, 1), score=round(ratio, 1), p=float(f"{chance:.2g}"),
            examples=[_example(t.prose, tail) for t in hits[c][:3]],
        ))
    return out


def _is_signature(sentence: str) -> bool:
    return lc.unescape(sentence).lstrip().startswith(("—", "–"))


def _body(text: Text) -> list[str]:
    """The text's sentences without a closing signature line ("— Minister of the Interior")."""
    sentences = [s for s in _sentences(text.prose) if s.strip()]
    while sentences and _is_signature(sentences[-1]):
        sentences.pop()
    return sentences


def _sentence_texts(text: Text) -> list[str]:
    return [lc.unescape(s).strip() for s in _body(text)]


# --- closings ------------------------------------------------------------------------------

KICKER_LEADS = ("nobody", "no one", "only", "still,", "and yet", "whether", "for now")
_LEAD = re.compile(r"^\W*(" + "|".join(re.escape(lead) for lead in KICKER_LEADS) + r")(?![\w'’])", re.I)


def closing(text: Text) -> str | None:
    """The final sentence's words, lowercased, when the text has more than one sentence and the
    closing holds no markup."""
    sentences = _sentence_texts(text)
    if len(sentences) < 2:
        return None
    tokens = _TOKEN.findall(sentences[-1])
    if not tokens or lc.MARKUP_TOKEN in tokens:
        return None
    return " ".join(w.lower() for w in tokens)


def kicker_lead(text: Text) -> str | None:
    sentences = _sentence_texts(text)
    if len(sentences) < 2:
        return None
    m = _LEAD.match(sentences[-1])
    return m.group(1).lower() if m else None


def is_kicker(text: Text) -> bool:
    """A final sentence of at most 8 words and at most half the text's mean sentence length, after at
    least two longer sentences."""
    sentences = [s for s in _body(text) if lc.words(s)]
    if len(sentences) < 3 or lc.MARKUP_TOKEN in _TOKEN.findall(sentences[-1]):
        return False  # a final line of data ("Cost: [GetCost]") is not a kicker
    lengths = [len(lc.words(s)) for s in sentences]
    last = lengths[-1]
    mean = sum(lengths) / len(lengths)
    return last <= 8 and last <= mean / 2 and sum(1 for n in lengths[:-1] if n > last) >= 2


def detect_closings(mod: list[Text], vanilla: list[Text], *, floor_chains=3, min_ratio=5.0,
                    absent_floor=4) -> list[Finding]:
    """`closing`: the same final sentence, or the same first three words of one, across chains.
    `kicker-shape`: per chain, texts ending on a short kicker line. `kicker-lead`: closings that open
    on a stock lead ("Nobody", "Still,", "For now"), as a rate."""
    vocabulary = _mod_vocabulary(mod)
    texts, ref = _prose(mod), _prose(vanilla)
    mod_totals, vanilla_totals = Counter(t.kind for t in texts), Counter(t.kind for t in ref)

    def patterns(t: Text) -> set[str]:
        c = closing(t)
        if c is None:
            return set()
        words = c.split(" ")
        out = {c}
        if len(words) > 3:
            out.add(" ".join(words[:3]) + " …")
        return {p for p in out if _content(p.split(" ")) and not _is_vocabulary(p, vocabulary)}

    groups: dict[str, list[int]] = defaultdict(list)
    for i, t in enumerate(texts):
        for pattern in patterns(t):
            groups[pattern].append(i)
    floor = min(floor_chains, absent_floor)
    groups = {g: idx for g, idx in groups.items() if len({texts[i].chain for i in idx}) >= floor}
    vanilla_hits: dict[str, Counter] = defaultdict(Counter)
    for t in ref:
        for pattern in patterns(t) & groups.keys():
            vanilla_hits[pattern][t.kind] += 1
    alpha = FAMILY_ALPHA / max(1, len(groups))
    words = _Words(texts, ref)
    same = []
    for g, idx in groups.items():
        f = _compare("closing", g, idx, texts, vanilla_hits[g], mod_totals, vanilla_totals, tail=True)
        # A closing's first three words ("Nobody has yet …") seldom hold two content words, as an opening's.
        if _flagged(f, sum(vanilla_hits[g].values()), floor_chains, min_ratio, absent_floor, alpha) \
                and words.specific(f, min_content=1 if g.endswith("…") else MIN_CONTENT_WORDS):
            same.append(f)
    out = _group(same)

    leads: dict[str, list[int]] = defaultdict(list)
    for i, t in enumerate(texts):
        lead = kicker_lead(t)
        if lead:
            leads[lead].append(i)
    v_leads: dict[str, Counter] = defaultdict(Counter)
    for t in ref:
        lead = kicker_lead(t)
        if lead:
            v_leads[lead][t.kind] += 1
    for lead, idx in leads.items():
        f = _compare("kicker-lead", lead, idx, texts, v_leads[lead], mod_totals, vanilla_totals, tail=True)
        if _flagged(f, sum(v_leads[lead].values()), floor_chains, min_ratio, absent_floor,
                    FAMILY_ALPHA / len(KICKER_LEADS)):
            out.append(f)

    out += _chain_rates("kicker-shape", [t for t in texts if len(_sentences(t.prose)) >= 3],
                        [t for t in ref if len(_sentences(t.prose)) >= 3], is_kicker, min_ratio=min_ratio,
                        tail=True)
    return out


# --- sentence shapes -----------------------------------------------------------------------

_ITEM = r"[A-Za-z][\w'’-]*(?: [A-Za-z][\w'’-]*){0,2}"
_TRIAD = re.compile(rf"(?<![\w'’-])(?<!, )({_ITEM}), ({_ITEM}),? (?:and|or) ({_ITEM})(?=\s*[.,;:!?)\"”]|\s*$)")
_DASH = r"(?:—|–| - )"
_TAGLINE = re.compile(rf"^(?P<head>[^—–:]*?\w[^—–:]*?)\s*(?:{_DASH}|:(?=\s))\s*(?P<tail>[^—–:]+?)\s*[.!?]?[\"”]?$")
_TITLE = re.compile(rf"^\s*(?P<head>[^—–:]+?)\s*(?:{_DASH}|:(?=\s))\s*(?P<tail>[^—–:]+?)\s*$")
_RANGE = re.compile(r"\d\s*[–—-]\s*\d")
_CONTRAST = (
    re.compile(r"\bnot (?:[\w'’-]+ ){0,5}?[\w'’-]+, but\b", re.I),
    re.compile(r"[\w'’-], not (?:a |an |the )?[\w'’-]+(?: [\w'’-]+){0,3}[.;!?]", re.I),
    re.compile(r"\b(?:is|was|are|were)(?:n['’]t| not)\b[^.!?]{0,80}[.!?][\"”]?\s+(?:It|This|That|They)(?:['’]s| is| was| are| were)\b"),
)
_QUOTES = '"“”'
DESCRIPTION_KINDS = frozenset({"event_desc", "modifier_desc", "law_desc", "tech_desc", "concept_desc",
                               "setting_desc", "entity_desc"})


def _markup_free(*items: str) -> bool:
    return not any(lc.MARKUP_TOKEN in item.split() for item in items)


def triads(text: str) -> int:
    """How many "A, B and C" lists of one- to three-word items the text holds."""
    return sum(1 for m in _TRIAD.finditer(lc.unescape(text)) if _markup_free(*m.groups()))


def has_triad(text: str) -> bool:
    return triads(text) > 0


def has_tagline(text: str) -> bool:
    """A sentence that is a clause of two words or more, a dash or colon, then one to five words."""
    for sentence in _sentences(text):
        sentence = lc.unescape(sentence).strip()
        if not any(c in sentence for c in "—–:") and " - " not in sentence or _RANGE.search(sentence):
            continue
        m = _TAGLINE.match(sentence)
        if m and len(lc.words(m["head"])) >= 2 and 1 <= len(lc.words(m["tail"])) <= 5 \
                and _markup_free(m["head"], m["tail"]):
            return True
    return False


def has_title_tagline(title: str) -> bool:
    """A title in two parts across a dash or colon: "Rebuild — A Nation Reborn"."""
    m = _TITLE.match(lc.unescape(title))
    return bool(m and not _RANGE.search(title) and lc.words(m["head"]) and 1 <= len(lc.words(m["tail"])) <= 5
                and _markup_free(m["head"], m["tail"]))


def has_contrast(text: str) -> bool:
    """"not X, but Y", "X, not Y.", "isn't X. It's Y.\""""
    plain = lc.unescape(text)
    return any(r.search(plain) for r in _CONTRAST)


def has_rhetorical_question(text: str) -> bool:
    """A sentence ending in a question mark, outside quoted speech."""
    for sentence in _sentences(text):
        sentence = lc.unescape(sentence).strip()
        if sentence.endswith("?") and not any(q in sentence for q in _QUOTES):
            return True
    return False


def detect_shapes(mod: list[Text], vanilla: list[Text], *, min_ratio=5.0) -> list[Finding]:
    """Per chain, against vanilla's rate for the same kinds: `triad`, `stacked-triad` (two or more in
    one text), `tagline` (in prose, or a two-part title), `contrast`, `rhetorical-question`
    (descriptions only)."""
    texts, ref = _prose(mod), _prose(vanilla)

    def tagline(t: Text) -> bool:
        return has_title_tagline(t.prose) if t.kind == "event_title" else has_tagline(t.prose)

    def titled(texts_: list[Text], src: list[Text]) -> list[Text]:
        return texts_ + [t for t in src if t.kind == "event_title"]

    out = []
    out += _chain_rates("triad", texts, ref, lambda t: has_triad(t.prose), min_ratio=min_ratio)
    out += _chain_rates("stacked-triad", texts, ref, lambda t: triads(t.prose) >= 2, min_ratio=min_ratio)
    out += _chain_rates("tagline", titled(texts, mod), titled(ref, vanilla), tagline, min_ratio=min_ratio)
    out += _chain_rates("contrast", texts, ref, lambda t: has_contrast(t.prose), min_ratio=min_ratio)
    out += _chain_rates("rhetorical-question", [t for t in texts if t.kind in DESCRIPTION_KINDS],
                        [t for t in ref if t.kind in DESCRIPTION_KINDS],
                        lambda t: has_rhetorical_question(t.prose), min_ratio=min_ratio)
    return out


# --- punctuation ---------------------------------------------------------------------------

MARKS = {"—": "em dash", ":": "colon", ";": "semicolon", "!": "exclamation mark"}
MIN_WORDS = 200          # a chain's text of one kind is measured from this many words up
MIN_REFERENCE_CHAINS = 10
PUNCTUATION_MARGIN = 3.0  # times vanilla's percentile, so a chain just over it is not news
PUNCTUATION_FLOOR = 0.25  # marks per 100 words: below one in 400 words no reader notices a density


_CLAUSE_COLON = re.compile(r":\s+[a-z\"“]")


def count_marks(text: str, mark: str) -> int:
    """The text's uses of `mark`. A dash counts an em dash or a spaced en dash; a colon counts only one
    that opens a clause (a lower-case word or a quote follows), not a label's ("Cost: 5")."""
    plain = lc.unescape(text)
    if mark == ":":
        return len(_CLAUSE_COLON.findall(plain))
    return plain.count(mark) + (plain.count(" – ") if mark == "—" else 0)


def _chain_kind_rates(texts: list[Text]) -> dict[tuple[str, str], tuple[int, dict[str, int], list[Text]]]:
    """(chain, kind) -> (words, marks by mark, texts), for chain-kinds of MIN_WORDS words or more."""
    words: Counter = Counter()
    counts: dict[tuple[str, str], Counter] = defaultdict(Counter)
    members: dict[tuple[str, str], list[Text]] = defaultdict(list)
    for t in texts:
        key = (t.chain, t.kind)
        words[key] += len(lc.words(t.prose))
        members[key].append(t)
        for mark in MARKS:
            counts[key][mark] += count_marks(t.prose, mark)
    return {k: (n, counts[k], members[k]) for k, n in words.items() if n >= MIN_WORDS}


def _percentile(values: list[float], pct: float) -> float:
    values = sorted(values)
    return values[min(len(values) - 1, int(round(pct / 100 * (len(values) - 1))))]


def detect_punctuation(mod: list[Text], vanilla: list[Text], *, percentile=95) -> list[Finding]:
    """Em dashes, colons, semicolons and exclamation marks per 100 words: a chain whose text of some
    kind uses one, in three texts or more, at more than PUNCTUATION_MARGIN times vanilla's `percentile`
    for that kind (and above PUNCTUATION_FLOOR). One finding per mark, listing the chains. Rates here
    are marks per 100 words: the highest chain's, and the lowest line crossed; the ratio is the mean of
    how far each chain is over its line."""
    ref = _chain_kind_rates(_prose(vanilla))
    cut: dict[tuple[str, str], float] = {}
    for kind in {k for _, k in ref}:
        rows = [(n, c) for (_, k), (n, c, _) in ref.items() if k == kind]
        if len(rows) < MIN_REFERENCE_CHAINS:
            continue
        for mark in MARKS:
            cut[(kind, mark)] = _percentile([100 * c[mark] / n for n, c in rows], percentile)
    flagged: dict[str, list] = defaultdict(list)
    for (chain, kind), (n, counts, members) in _chain_kind_rates(_prose(mod)).items():
        for mark in MARKS:
            if (kind, mark) not in cut:
                continue
            rate = 100 * counts[mark] / n
            line = max(cut[(kind, mark)] * PUNCTUATION_MARGIN, PUNCTUATION_FLOOR)
            users = [t for t in members if count_marks(t.prose, mark)]
            if len(users) >= 3 and rate > line:
                flagged[mark].append((chain, kind, rate, line, users))
    out = []
    for mark, rows in flagged.items():
        # One finding per mark: the habit is the mark, and the chains are where it shows.
        rows.sort(key=lambda r: -r[2] / r[3])
        chains = sorted({r[0] for r in rows})
        users = [t for *_, us in rows for t in us]
        ratio = sum(r[2] / r[3] for r in rows) / len(rows)
        pattern = f"{mark} {MARKS[mark]}"
        out.append(Finding(
            id=finding_id("punctuation", pattern), detector="punctuation", pattern=pattern,
            kinds=sorted({r[1] for r in rows}), chains=chains, keys=sorted({t.key for t in users}),
            mod_rate=round(max(r[2] for r in rows), 2), vanilla_rate=round(min(r[3] for r in rows), 2),
            ratio=round(ratio, 1), score=round(ratio * len(chains), 1), p=1.0,
            examples=[_example(t.prose) for t in users[:3]], variants=[f"{mark} in {c}" for c in chains],
        ))
    return out


DETECTORS = (detect_phrases, detect_openings, detect_closings, detect_shapes, detect_punctuation)


def member_ids(f: Finding) -> list[str]:
    """The ids of the finding's pattern and of each pattern grouped under it (a phrasing, a chain)."""
    return sorted({finding_id(f.detector, p) for p in [f.pattern, *f.variants]})


def is_allowlisted(f: Finding, allow: dict) -> bool:
    """A verdict on every member: the review writes one line per member, so a group whose top pattern
    changes stays allowlisted, and a new phrasing or a new chain joining it raises it again."""
    return all(i in allow for i in member_ids(f))


def run(mod: list[Text], vanilla: list[Text], allow: dict[str, AllowEntry] | None = None) -> list[Finding]:
    """Every detector's findings, allowlisted ones marked, highest score first."""
    allow = allow or {}
    findings = [f for detector in DETECTORS for f in detector(mod, vanilla)]
    for f in findings:
        f.allowlisted = is_allowlisted(f, allow)
    return sorted(findings, key=lambda f: (-f.score, f.detector, f.pattern))


# --- output --------------------------------------------------------------------------------

def to_json(findings: list[Finding]) -> str:
    return json.dumps([asdict(f) for f in findings], indent=1, ensure_ascii=False) + "\n"


def to_markdown(findings: list[Finding]) -> str:
    lines = ["# Loc AI tells: the corpus report", "",
             "What the mod's English text does far more often than vanilla's, by detector, highest score first.",
             "Rates are texts per 1,000 of the kinds named. Allowlisted findings (judged not a problem) are marked.",
             ""]
    for f in findings:
        mark = " (allowlisted)" if f.allowlisted else ""
        lines.append(f"## `{f.id}` {f.detector}: \"{f.pattern}\"{mark}")
        lines.append(f"{len(f.keys)} texts in {len(f.chains)} chains ({', '.join(f.kinds)}); "
                     f"mod {f.mod_rate}, vanilla {f.vanilla_rate}, ratio {f.ratio}, score {f.score}")
        if f.variants:
            lines.append("Also: " + "; ".join(f'"{v}"' for v in f.variants[:8]) + (" ..." if len(f.variants) > 8 else ""))
        lines.append("Keys: " + ", ".join(f"`{k}`" for k in f.keys[:12]) + (" ..." if len(f.keys) > 12 else ""))
        for example in f.examples:
            lines.append(f"> {example}")
        lines.append("")
    if not findings:
        lines.append("No findings.")
    return "\n".join(lines) + "\n"


def texts_from_values(values: dict[str, str], files: dict[str, str] | None = None) -> list[Text]:
    """A corpus from {key: value}: each text's kind from its key, and its chain from its key and the
    file named for it in `files` (an event's namespace needs no file)."""
    files = files or {}
    out = []
    for key, value in values.items():
        file = files.get(key, "corpus")
        out.append(Text(key, value, lc.prose(value), lc.kind_of(key, file, value), lc.chain_of(key, file),
                        file, 0, ""))
    return out


def read_corpus(path: Path, side: str = "before") -> list[Text]:
    """A replay corpus: a directory of loc files (a git snapshot of localization/english), a rewrite-pairs
    file (extract_rewrite_pairs.py) whose `side` ("before" or "after") is read, or a JSON {key: value}.
    A plain {key: value} names no files, so its non-event keys share one chain."""
    if Path(path).is_dir():
        return lc.mod_texts(Path(path))
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if isinstance(data, dict) and "pairs" in data:
        return texts_from_values({p["key"]: p[side] for p in data["pairs"]},
                                 {p["key"]: p["file"] for p in data["pairs"]})
    return texts_from_values(data)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--json", type=Path, help="Write the findings as JSON here.")
    parser.add_argument("--markdown", type=Path, help="Write the report here (default: print it).")
    parser.add_argument("--keys", nargs="+", metavar="KEY",
                        help="Only findings that involve these keys: a writer's check on new text.")
    parser.add_argument("--corpus", type=Path,
                        help="Read the mod side from this directory of loc files, rewrite-pairs file or JSON "
                             "{key: value} instead of localization/english: a replay of older text.")
    parser.add_argument("--side", choices=("before", "after"), default="before",
                        help="Which side of a rewrite-pairs --corpus to read (default: before).")
    args = parser.parse_args(argv)

    mod = read_corpus(args.corpus, args.side) if args.corpus else lc.mod_texts()
    findings = run(mod, lc.vanilla_texts(), read_allowlist())
    if args.keys:
        known = {t.key for t in mod}
        unknown = [k for k in args.keys if k not in known]
        if unknown:
            print("not in the corpus, so not checked: " + ", ".join(unknown), file=sys.stderr)
        wanted = set(args.keys)
        findings = [f for f in findings if wanted & set(f.keys)]
    if args.json:
        args.json.write_text(to_json(findings), encoding="utf-8")
    report = to_markdown(findings)
    if args.markdown:
        args.markdown.write_text(report, encoding="utf-8")
    elif not args.json:
        sys.stdout.write(report)
    return 0


if __name__ == "__main__":
    sys.exit(main())
