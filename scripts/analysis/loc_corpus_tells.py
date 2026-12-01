#!/usr/bin/env python3
"""What the mod's English text does far more often than vanilla's: the corpus report.

    python3 scripts/analysis/loc_corpus_tells.py                 # the report, as markdown
    python3 scripts/analysis/loc_corpus_tells.py --json out.json # the findings, for the review queue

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
        if not line.strip() or line.startswith("#"):
            continue
        parts = (line.split("\t") + [""] * 5)[:5]
        out[parts[0]] = AllowEntry(*parts)
    return out


# --- text helpers --------------------------------------------------------------------------

def segments(text: Text) -> list[list[str]]:
    """Lowercased word runs of each sentence, broken at markup: a phrase never spans a data call."""
    out = []
    for sentence in lc.sentences(text.prose):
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


# Kinds whose short texts name things: entity and concept names, journal labels.
VOCABULARY_KINDS = frozenset({"name", "je_text"})


def _mod_vocabulary(mod: list[Text]) -> set[tuple[str, ...]]:
    """The mod's own names, as content-word sequences of two words or more: each `name` or journal
    label of four words or fewer. A short option or title is not a name ("Hold the line." is the kind
    of text the report looks for), and a one-word name ("Government") is too common a word to hide by."""
    names = set()
    for t in mod:
        if t.kind in VOCABULARY_KINDS and len(lc.words(t.prose)) <= 4:
            content = tuple(_content(w.lower() for w in _TOKEN.findall(lc.unescape(t.prose)) if w != lc.MARKUP_TOKEN))
            if len(content) >= 2:
                names.add(content)
    return names


def _is_vocabulary(pattern: str, names: set[tuple[str, ...]]) -> bool:
    """The pattern holds a name's whole content-word sequence."""
    content = tuple(_content(pattern.split()))
    return any(content[i:i + len(name)] == name for name in names for i in range(len(content) - len(name) + 1))


# --- the comparison every detector shares ---------------------------------------------------

def _compare(detector: str, pattern: str, hits: list[int], texts: list[Text], vanilla_hits: Counter,
             mod_totals: Counter, vanilla_totals: Counter) -> Finding:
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
        examples=[texts[i].prose[:240] for i in hits[:3]],
    )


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
    flagged = []
    for g, idx in candidates.items():
        f = _compare("phrase", g, sorted(idx), texts, vanilla_hits[g], mod_totals, vanilla_totals)
        if _flagged(f, sum(vanilla_hits[g].values()), floor_chains, min_ratio, absent_floor, alpha):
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
    out = []
    for g, idx in groups.items():
        f = _compare("opening", g, idx, texts, vanilla_hits[g], mod_totals, vanilla_totals)
        if _flagged(f, sum(vanilla_hits[g].values()), floor_chains, min_ratio, absent_floor, alpha):
            out.append(f)
    return out


DETECTORS = (detect_phrases, detect_openings)


def is_allowlisted(f: Finding, allow: dict) -> bool:
    """A verdict on the finding or on any pattern grouped under it: the group's top pattern can change
    as text is added, and the verdict should hold."""
    return f.id in allow or any(finding_id(f.detector, v) in allow for v in f.variants)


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


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--json", type=Path, help="Write the findings as JSON here.")
    parser.add_argument("--markdown", type=Path, help="Write the report here (default: print it).")
    args = parser.parse_args(argv)

    findings = run(lc.mod_texts(), lc.vanilla_texts(), read_allowlist())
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
