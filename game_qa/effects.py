"""Count the scripted effects a run will load, so that a launch past the largest total measured to load is refused
before anything is launched (#2193 part 1).

A player's game never finishes loading once vanilla and its loaded mods together define more than about 8,189
top-level scripted effects, on 1.15.2 (2026-11-30) and 1.15.3 (2026-12-11) alike. The harness's own launches on
1.15.3 past that line are inconsistent: they loaded every total tried up to 70,000 (2026-12-01, #2237) and the mod at
8,290 (2026-12-11), and hung at 8,199 (2026-12-12, #2554; docs/guides/scripting_best_practices.md, "The Game Hangs on
Load Once Vanilla and Its Mods Define About 8,190 Scripted Effects (1.15.2 and 1.15.3)"). So this refusal guards the harness's launches, not a player's: it stands at
the edge of what a harness launch was seen to load (`MEASURED_LOADS`), where nothing is known, and a run that large
is likelier a generator gone wrong than a mod meant to be so. A run that loads under it proves nothing about a
player's game; the budget script's `--check` holds the mod under the player's line. The counter and the figures are `scripts/analysis/scripted_effect_budget.py`'s, loaded from the
checkout this runs in, so that there is one counter and the count is made as the measurements were: vanilla as the
budget's constant (VANILLA_EFFECTS), and each mod's `common/scripted_effects/*.txt` by `effect_names`.

The mods are taken in the order the run loads them. A file at the same name in a later mod replaces the earlier one's,
as the engine reads one file per path; a mod whose `.metadata/metadata.json` lists `common/scripted_effects` among
its `replace_paths` drops vanilla's and every earlier mod's files there. A name defined twice among the mods counts
once (the engine creates no second entry: "Duplicated key … will not be created"); a mod's name that vanilla also
defines counts on top of the constant, as the measurements counted it. A mod folder that cannot be read is listed in
`not_counted`, and the count is then a floor.
"""
from __future__ import annotations

import importlib.util
import json
from collections.abc import Sequence
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
BUDGET_SCRIPT = Path("scripts") / "analysis" / "scripted_effect_budget.py"
EFFECTS_DIR = Path("common") / "scripted_effects"
CODE = "effect_ceiling"
NEXT = ("past the largest total measured to load, a generator writing one effect per entity is the likelier cause: "
        "free room in the mod (`python3 scripts/analysis/scripted_effect_budget.py --families` lists the families one "
        "parameterized effect could replace), name fewer setups at `start`, or leave a variant mod out; then deploy "
        "and start again. A run meant to be that large is measured first (`python3 scripts/analysis/"
        "effect_ceiling_probe.py`, with the owner's go-ahead)")
_budget = None


class EffectsError(Exception):
    """The counter could not be loaded: nothing was counted."""


def budget(repo: Path = REPO):
    """The budget script's module (its counter and its measured figures), loaded once."""
    global _budget
    if _budget is None:
        path = Path(repo) / BUDGET_SCRIPT
        try:
            spec = importlib.util.spec_from_file_location("scripted_effect_budget", path)
            if spec is None or spec.loader is None:
                raise EffectsError("%s could not be loaded" % path)
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
        except (OSError, SyntaxError, ImportError) as e:
            raise EffectsError("%s could not be loaded: %s" % (path, e)) from e
        _budget = module
    return _budget


def _replaces_effects(root: Path) -> bool:
    """Whether the mod at `root` replaces vanilla's (and earlier mods') scripted-effects folder."""
    try:
        meta = json.loads((Path(root) / ".metadata" / "metadata.json").read_text("utf-8-sig"))
        paths = (meta.get("game_custom_data") or {}).get("replace_paths") or []
    except (OSError, ValueError, AttributeError):
        return False
    return any(isinstance(p, str) and p.replace("\\", "/").strip("/").lower() == EFFECTS_DIR.as_posix()
               for p in paths)


def count(sources: Sequence[tuple[str, Path | None]]) -> dict:
    """What a run loads, counted. `sources` are (label, the mod's folder as WSL names it, or None when it could not be
    found from WSL), in load order, the overlay last. The reply: `total`, `loads_at_most` (MEASURED_LOADS), `hangs_at`
    (MEASURED_HANGS: None when no total was seen to hang), `measured_on` (the game version both were measured on),
    `over` (how many past what loaded, 0 when none), `spare`, `by_source` (the names each brings
    that none before it did; vanilla's is the constant), `vanilla` (its version, or that a mod replaced its folder)
    and `not_counted` (sources that could not be read, with why). Raises EffectsError when the counter cannot be
    loaded."""
    b = budget()
    files: dict[str, tuple[str, list[str]]] = {}
    not_counted: list[dict] = []
    vanilla = b.VANILLA_EFFECTS
    vanilla_note = "the budget's figure for vanilla %s" % b.VANILLA_VERSION
    for label, root in sources:
        if root is None:
            not_counted.append({"source": label, "why": "its folder could not be found from WSL"})
            continue
        root = Path(root)
        if not root.is_dir():
            not_counted.append({"source": label, "why": "%s is not a folder that can be read" % root})
            continue
        if _replaces_effects(root):
            files, vanilla = {}, 0
            vanilla_note = "replaced by %s (replace_paths), with every earlier mod's effects" % label
        folder = root / EFFECTS_DIR
        try:
            found = sorted(p for p in folder.glob("*.txt") if p.is_file()) if folder.is_dir() else []
        except OSError as e:
            not_counted.append({"source": label, "why": "%s could not be listed: %s" % (folder, e)})
            continue
        for path in found:
            try:
                text = path.read_text(encoding="utf-8-sig", errors="replace")
            except OSError as e:
                not_counted.append({"source": label, "why": "%s could not be read: %s" % (path, e)})
                continue
            files[path.name] = (label, b.effect_names(text))
    by_source: dict[str, int] = {"vanilla": vanilla}
    names: set[str] = set()
    for label, _ in sources:
        by_source.setdefault(label, 0)
    for label, found_names in files.values():
        fresh = set(found_names) - names
        by_source[label] += len(fresh)
        names |= fresh
    total = len(names) + vanilla
    return {"total": total, "loads_at_most": b.MEASURED_LOADS, "hangs_at": b.MEASURED_HANGS,
            "measured_on": b.MEASURED_ON, "over": max(0, total - b.MEASURED_LOADS),
            "spare": max(0, b.MEASURED_LOADS - total), "by_source": by_source, "vanilla": vanilla_note, "not_counted": not_counted}


def detail(counted: dict) -> str:
    """The refusal's text for a run past the largest total measured to load."""
    measured = "the %d measured to load on vanilla %s" % (counted["loads_at_most"], counted.get("measured_on", "?"))
    if counted.get("hangs_at") is None:
        known = "no total was seen to hang there, so past it nothing is known (1.15.2 hung at 8,190)"
    else:
        known = "the game hangs while loading at %d" % counted["hangs_at"]
    text = ("the run would load %d scripted effects (vanilla, its mods and the harness's overlay), %d more than %s: "
            "%s (scripts/analysis/scripted_effect_budget.py). Nothing was launched"
            % (counted["total"], counted["over"], measured, known))
    if counted.get("not_counted"):
        text += ("; %d of the run's mods could not be counted, so it is at least that many"
                 % len(counted["not_counted"]))
    return text


def summary(counted: dict) -> dict:
    """What a reply carries of a count that let the run go on."""
    out = {k: counted[k] for k in ("total", "spare", "loads_at_most")}
    if counted.get("not_counted"):
        out["not_counted"] = counted["not_counted"]
        out["detail"] = ("%d of the run's mods could not be counted (`not_counted`), so the %d is a floor: they may "
                         "take it past the largest total measured to load, and should that load hang, the run's load "
                         "watch ends it"
                         % (len(counted["not_counted"]), counted["total"]))
    return out
