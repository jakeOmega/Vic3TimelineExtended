#!/usr/bin/env python3
"""Write a deploy copy of the mod's script in which every scripted effect called from one place is written in place.

A player's game hangs on load past about 8,190 scripted effects, vanilla's and every mod's together
(`scripts/analysis/scripted_effect_budget.py`). In the repo a helper with one caller is worth its name: it is read,
tested and audited as a unit. In the game it is one more effect toward the line and buys nothing, since the engine
expands a scripted effect in place anyway. So the repo keeps its helpers and the deploy step flattens them: this
script writes, under `build/flat/`, every `common/` and `events/` file the flattening changes, and `deploy.sh` ships
those copies in place of the repo's.

What is flattened: an effect whose name appears exactly once in the mod's script outside its own definition, as a
call (`name = yes`, or `name = { K = v ... }` with only plain `K = v` pairs that pass every `$PARAM$` the body uses).
What is kept: a name vanilla also defines, one a name built from a parameter could spell (`te_x_$KEY$ = yes`), one
passed by name as a value, a recursive one, one whose body has `[[PARAM]` blocks or any `$` that is not a plain
`$PARAM$` or `$PARAM|default$`, one that a companion mod's script (`companions/*/`) names or could build, since it
loads beside the deployed copy, and the names in `KEEP` (the QA harness, the console and the companions use them by name).

Line numbers are mostly kept: the body goes on the line of the call, comments dropped and whitespace folded, followed by as
many blank lines as the call spanned, and a definition is replaced by as many blank lines as it had. So a line the
game's log names in a deployed file is the same line in the repo; an error inside a flattened body names the line of
its call. The exception is a body too long for one line (`LONG_LINE`): it keeps its own lines, so every line below it in
that file shifts. To place such a line, write a copy with `--out` and read it there.

    python3 scripts/flatten_scripted_effects.py                    # write build/flat/, print the counts
    python3 scripts/flatten_scripted_effects.py --dry-run          # counts only
    python3 scripts/flatten_scripted_effects.py --list             # the changed paths, one per line (deploy.sh)
    python3 scripts/flatten_scripted_effects.py --names            # the flattened effects: no longer callable by name
                                                                   # in the game (a QA setup, the console)
"""
from __future__ import annotations

import argparse
import os
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "scripts"))
sys.path.insert(0, str(REPO_ROOT / "scripts" / "analysis"))

from inline_scripted_effects import close_brace, parse_args  # noqa: E402
from scripted_effect_inventory import vanilla_effect_names  # noqa: E402

SCRIPT_DIRS = ("common", "events")
EFFECTS_DIR = Path("common") / "scripted_effects"
OUT_DIR = REPO_ROOT / "build" / "flat"

# Names used from outside the mod's own script, kept as effects: the QA harness's setups, the console and the companion
# mods. A companion in this checkout is read as well (`companion_uses`), but its players' main mod is built from `main`,
# which may not hold the companion yet, so what it uses stands here too: the first is called by
# companions/late_start_1946, which replaces the file of the second, and the others are called by companions/modern_start_2026.
KEEP: frozenset[str] = frozenset({
    "te_demog_rf_move",
    "te_demog_start_ring",
    "sr_restore_milestone_rewards",
    "gw_snapshot_country_emissions_effect",
    # What a start date makes its organizations with (docs/systems/mod_systems/organizations.md).
    "te_io_store_make",
    "te_io_draft",
    "te_io_join",
    "te_io_activate",
    "te_io_ch_make",
    "te_io_ch_hold_council",
    # Sanctions that stand from the first day, and the clergy its towns hire after the opening census.
    "te_sx_lay",
    "te_ig_attraction_refresh",
    # A company's Private Actors record, for a start that lists a player's companies on the first day.
    "te_pa_make_record",
    # What a start date gives the members of a common currency (docs/systems/mod_systems/monetary_policy.md, "What a
    # start sets for a common currency").
    "te_mon_union_give_opt_out",
    "te_mon_union_set_support",
})

_IDENT = re.compile(r"(?<![\w$.:@])[A-Za-z_][A-Za-z0-9_]*(?![\w$])")
_PARAM = re.compile(r"\$([A-Za-z0-9_]+)(?:\|([^$]*))?\$")
_DEF = re.compile(r"^([A-Za-z_][A-Za-z0-9_]*)\s*=\s*\{", re.M)
_TOP = re.compile(r"^[A-Za-z_][A-Za-z0-9_.:]*\s*=\s*\{", re.M)
_OPENS = re.compile(r"\s*=\s*\{")
_CALLED = re.compile(r"\s*=\s*(yes\b|\{)")
_BUILT = re.compile(r"([A-Za-z0-9_]*\$[A-Za-z0-9_|]+\$[A-Za-z0-9_$|]*)\s*=\s*(?:yes\b|\{)")


COMPANION = "a companion mod uses it"


class Skip(Exception):
    pass


_MASKED = re.compile(r'"([^"\n]*)("?)|#[^\n]*')


def mask(text: str) -> str:
    """`text` with every comment and the inside of every quoted string blanked, same length, newlines kept (what
    `inline_scripted_effects.mask` does, by regex: it runs on every file at each deploy)."""
    def blank(m: re.Match) -> str:
        if m.group(0)[0] == "#":
            return " " * len(m.group(0))
        return '"' + " " * len(m.group(1)) + m.group(2)
    return _MASKED.sub(blank, text)


_LINE_TOKENS = re.compile(r'"[^"\n]*"|"|#[^\n]*|\s+')


_SPACES = re.compile(r'"[^"\n]*"| {2,}')


def one_line(raw: str) -> str:
    """`raw` script on one line: comments dropped, whitespace outside quoted strings folded to single spaces."""
    def fold(m: re.Match) -> str:
        tok = m.group(0)
        if tok == '"':
            raise Skip("a quoted string runs past its line")
        if tok[0] == '"':
            return tok
        return "" if tok[0] == "#" else " "
    once = _LINE_TOKENS.sub(fold, raw)
    # A comment between two runs of whitespace leaves two spaces.
    return _SPACES.sub(lambda m: m.group(0) if m.group(0)[0] == '"' else " ", once).strip()


def occurrences(text: str, name: str) -> list[int]:
    """Where `name` stands as a whole word in `text` (not part of a longer name, a `scope:`, a `$PARAM$` or a
    `.`-path). `str.find` rather than a regex: this runs once per effect over files of up to a megabyte."""
    out, i, n = [], text.find(name), len(name)
    while i != -1:
        before = text[i - 1] if i else " "
        after = text[i + n] if i + n < len(text) else " "
        if not (before.isalnum() or before in "_$.:@") and not (after.isalnum() or after in "_$"):
            out.append(i)
        i = text.find(name, i + n)
    return out


_NO_COMMENTS = re.compile(r'"[^"\n]*"|#[^\n]*')

# Write a body only into another scripted effect, never into an on_action, event, journal entry or scripted gui.
# The first deploy flattened into those too, and a player's launch hung after the events loaded (2026-12-21).
INTO_EFFECTS_ONLY = True

# The longest line a flattened body may make. The first deploy wrote every body on its call's line, one of them 2.4
# MB, and a player's launch hung after the events loaded (2026-12-21); a longer body keeps its lines instead.
LONG_LINE = 1000


def without_comments(raw: str) -> str:
    """`raw` with its comments dropped and its lines kept."""
    return _NO_COMMENTS.sub(lambda m: m.group(0) if m.group(0)[0] == '"' else "", raw)


def rendered(raw: str, indent: str, name: str) -> tuple[str, bool]:
    """A substituted body as it goes where the call stood: (text, whether it fits on one line). A body that would
    make a line past LONG_LINE keeps its own lines, re-indented to the call's, the first marked with the effect's
    name so that a log line in it can be traced."""
    flat = one_line(raw)
    if len(indent) + len(flat) <= LONG_LINE:
        return flat, True
    lines = [ln.strip() for ln in without_comments(raw).split("\n") if ln.strip()]
    if not lines:
        return "", True
    lines[0] += f"  # flattened: {name}"
    return "\n".join([lines[0]] + [indent + ln for ln in lines[1:]]), False


class Flattener:
    def __init__(self, root: Path = REPO_ROOT, into_effects_only: bool = INTO_EFFECTS_ONLY) -> None:
        self.root = root
        self.into_effects_only = into_effects_only
        self.files: dict[str, str] = {}
        for top in SCRIPT_DIRS:
            for path in sorted((root / top).rglob("*.txt")):
                self.files[str(path.relative_to(root))] = path.read_text(encoding="utf-8-sig")
        self.original = dict(self.files)
        self.masks: dict[str, str] = {}
        # gui files can name an effect too; they are read, never rewritten.
        self.gui_words: set[str] = set()
        for path in (root / "gui").rglob("*.gui"):
            self.gui_words.update(_IDENT.findall(mask(path.read_text(encoding="utf-8-sig", errors="replace"))))
        # The companion mods' script, read and never rewritten: it calls the main mod's effects by name in the game.
        self.companion_script = [mask(path.read_text(encoding="utf-8-sig", errors="replace"))
                                 for path in sorted((root / "companions").glob("*/*/**/*"))
                                 if path.suffix in (".txt", ".gui")
                                 and path.relative_to(root).parts[2] in (*SCRIPT_DIRS, "gui")]
        self.companion_words = {word for text in self.companion_script for word in _IDENT.findall(text)}
        self.companion_built = self.built_patterns(self.companion_script)

    def companion_uses(self, name: str) -> bool:
        """Whether a companion mod names the effect, to call or to redefine it, or could build its name."""
        return name in self.companion_words or any(rx.match(name) for rx in self.companion_built)

    def masked(self, rel: str) -> str:
        if rel not in self.masks:
            self.masks[rel] = mask(self.files[rel])
        return self.masks[rel]

    def splice(self, rel: str, start: int, end: int, new: str) -> None:
        """Replace `[start, end)` of a file with `new`, which holds no comment and only whole quoted strings: the
        cut falls in script, so the file's mask is spliced the same way rather than recomputed."""
        old_mask = self.masked(rel)
        self.files[rel] = self.files[rel][:start] + new + self.files[rel][end:]
        self.masks[rel] = old_mask[:start] + mask(new) + old_mask[end:]

    def definitions(self) -> dict[str, str]:
        """Effect name -> the file defining it (top level of a scripted-effects file, merge directives left out)."""
        defs: dict[str, str] = {}
        seen: set[str] = set()
        for rel in self.files:
            if Path(rel).parent != EFFECTS_DIR:
                continue
            masked = self.masked(rel)
            depth = 0
            for m in re.finditer(r"[{}]|^([A-Za-z_][A-Za-z0-9_:]*)\s*=\s*\{", masked, re.M):
                if m.group(0) == "}":
                    depth -= 1
                elif m.group(0) == "{":
                    depth += 1
                else:
                    if depth == 0:
                        name = m.group(1)
                        if ":" not in name:
                            if name in seen:
                                defs.pop(name, None)   # defined twice: the engine keeps one, leave both alone
                            else:
                                defs[name] = rel
                            seen.add(name)
                    depth += 1
        return defs

    def built_patterns(self, texts) -> list[re.Pattern]:
        out, seen = [], set()
        for text in texts:
            for m in _BUILT.finditer(text):
                token = m.group(1)
                if token in seen or not re.sub(r"\$[A-Za-z0-9_|]+\$", "", token).strip("_"):
                    continue
                seen.add(token)
                parts = re.split(r"\$[A-Za-z0-9_|]+\$", token)
                out.append(re.compile("^" + "[A-Za-z0-9_]+".join(map(re.escape, parts)) + "$"))
        return out

    def run(self, max_calls: int = 1) -> tuple[list[str], dict[str, str]]:
        defs = self.definitions()
        vanilla = vanilla_effect_names()
        built = self.built_patterns(map(self.masked, self.files))
        # name -> files whose text holds the word; kept current as bodies move.
        where: dict[str, set[str]] = {}
        counts: dict[str, int] = {}
        for rel in self.files:
            for word in _IDENT.findall(self.masked(rel)):
                if word in defs:
                    where.setdefault(word, set()).add(rel)
                    counts[word] = counts.get(word, 0) + 1
        done: list[str] = []
        skipped: dict[str, str] = {}
        # Leaves first is not needed for correctness, but inlining callees before their callers keeps each body
        # move to one step. Sort by name for a stable output.
        # VIC3_FLATTEN_LIMIT=N flattens only the first N it can, in name order: a bisect knob for a build that hangs.
        limit = int(os.environ.get("VIC3_FLATTEN_LIMIT", "0") or 0)
        for name in sorted(defs):
            if limit and len(done) >= limit:
                skipped[name] = "past VIC3_FLATTEN_LIMIT"
                continue
            reason = None
            if any(rx.match(name) for rx in built):
                reason = "a built name could reach it"
            elif name in vanilla:
                reason = "vanilla defines it"
            elif name in KEEP:
                reason = "kept by name"
            elif name in self.gui_words:
                reason = "named in a gui file"
            elif counts.get(name, 0) - 1 < 1:
                reason = "not called"
            elif counts.get(name, 0) - 1 > max_calls:
                reason = f"{counts[name] - 1} references"
            if reason:
                skipped[name] = reason
                continue
            try:
                self.inline(name, defs[name], where)
                done.append(name)
            except Skip as why:
                skipped[name] = str(why)
        return done, skipped

    def inline(self, name: str, def_rel: str, where: dict[str, set[str]]) -> None:
        dtext, dmask = self.files[def_rel], self.masked(def_rel)
        hits = [(i, d) for i in occurrences(dmask, name) if (i == 0 or dmask[i - 1] == "\n")
                and (d := _OPENS.match(dmask, i + len(name)))]
        if len(hits) != 1:
            raise Skip(f"{len(hits)} definitions")
        dstart, brace = hits[0][0], hits[0][1].end() - 1
        dclose = close_brace(dmask, brace)
        body = dtext[brace + 1:dclose]
        bmask = dmask[brace + 1:dclose]
        params_used = bool(_PARAM.search(bmask))
        if "[[" in bmask:
            raise Skip("a [[PARAM] block")
        if "$" in _PARAM.sub("", bmask):
            raise Skip("a $ that is not a plain $PARAM$")
        if occurrences(bmask, name):
            raise Skip("recursive")
        sites = []
        for rel in sorted(where.get(name, ())):
            for i in occurrences(self.masked(rel), name):
                if rel == def_rel and i == dstart:
                    continue
                sites.append((rel, i))
        if len(sites) != 1:
            raise Skip(f"{len(sites)} references found")
        rel, at = sites[0]
        if self.into_effects_only and Path(rel).parent != EFFECTS_DIR:
            raise Skip(f"its caller is in {Path(rel).parent}, not another effect")
        if self.parameterized_caller(rel, at) and not params_used:
            raise Skip("its caller is parameterized")
        ctext, cmask = self.files[rel], self.masked(rel)
        if rel == def_rel and dstart <= at <= dclose:
            raise Skip("recursive")
        after = _CALLED.match(cmask, at + len(name))
        if not after:
            raise Skip("named but not called")
        if after.group(1) == "yes":
            end, args = after.end(), {}
        else:
            ob = after.end() - 1
            cb = close_brace(cmask, ob)
            try:
                args = parse_args(ctext[ob + 1:cb], cmask[ob + 1:cb])
            except Exception as why:  # inline_scripted_effects.Skip
                raise Skip(str(why))
            end = cb + 1

        def sub(mm: re.Match) -> str:
            key, default = mm.group(1), mm.group(2)
            if key in args:
                return args[key]
            if default is not None:
                return default
            raise Skip(f"the call passes no {key}")

        indent_start = ctext.rfind("\n", 0, at) + 1
        indent = re.match(r"[ \t]*", ctext[indent_start:at]).group(0)
        text, fits = rendered(_PARAM.sub(sub, without_comments(body)), indent, name)
        if self.companion_uses(name):   # after every other refusal: with this reason, it would otherwise have gone
            raise Skip(COMPANION)
        # Drop the definition, keeping its lines, then put the body where the call stood: an effect block is a list
        # of statements, so this is what the engine's own expansion runs. Last position first, so the other holds.
        cut_def = (dstart, dclose + 1, "\n" * dtext.count("\n", dstart, dclose + 1))
        # One line keeps the call's line count; a long body shifts the lines below it in this file.
        cut_call = (at, end, text + ("\n" * ctext.count("\n", at, end) if fits else ""))
        cuts = [(def_rel, *cut_def), (rel, *cut_call)]
        for path, a, b, new in sorted(cuts, key=lambda c: (c[0], -c[1])):
            self.splice(path, a, b, new)
        for word in set(_IDENT.findall(mask(text))):
            where.setdefault(word, set()).add(rel)

    def parameterized_caller(self, rel: str, at: int) -> bool:
        """Whether the top-level block holding position `at` takes a `$PARAM$`. The engine expands a parameterized
        effect once for each set of arguments it is called with, so a plain body written into one is expanded that
        many times, where as an effect of its own it was read once: a player's launch hung on builds that did this
        (2026-12-21)."""
        masked = self.masked(rel)
        top = None
        for m in _TOP.finditer(masked, 0, at):
            top = m
        if top is None:
            return False
        close = close_brace(masked, top.end() - 1)
        return close > at and "$" in masked[top.end():close]

    def changed(self) -> list[str]:
        return sorted(rel for rel, text in self.files.items() if text != self.original[rel])

    def write(self, out: Path = OUT_DIR) -> list[str]:
        """Write each changed file under `out` (only where its contents differ, so its time holds for rsync), and
        remove any file there that is no longer changed."""
        changed = self.changed()
        keep = set()
        for rel in changed:
            target = out / rel
            keep.add(target)
            data = ("\ufeff" + self.files[rel]).encode("utf-8")
            if not target.exists() or target.read_bytes() != data:
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(data)
        if out.exists():
            for path in out.rglob("*"):
                if path.is_file() and path not in keep:
                    path.unlink()
        return changed


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--list", action="store_true", help="print the changed paths only")
    ap.add_argument("--names", action="store_true", help="print the flattened effects' names only")
    ap.add_argument("--skipped", action="store_true", help="print each effect left in place, and why")
    ap.add_argument("--out", type=Path, default=OUT_DIR)
    args = ap.parse_args(argv)
    flat = Flattener()
    before = len(flat.definitions())
    done, skipped = flat.run()
    changed = flat.write(args.out) if not args.dry_run else flat.changed()
    if args.list:
        print("\n".join(changed))
        return 0
    if args.names:
        print("\n".join(sorted(done)))
        return 0
    print(f"Flattened {len(done)} of {before} scripted effects into their one caller: {before - len(done)} left; "
          f"{len(changed)} files changed.")
    if args.skipped:
        for name, why in sorted(skipped.items()):
            print(f"  {name}: {why}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
