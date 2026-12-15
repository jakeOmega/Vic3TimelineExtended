"""Generate Private Actors' Directed Privatization: the dispatch that hands a firm government-owned building levels.

Design: the owner's brief of 2026-12-14, "Private Actors: Directed Privatization & Build Works (Mechanism A)",
Feature 1 (``docs/systems/mod_systems/private_actors.md`` § Directed Privatization). The player hands one of its firms
the levels its government owns in a building of one of the firm's types, for its market cost, at a discount or as a
grant. The move is two ``create_building`` calls with ``add_ownership`` and no ``level``, read in game on 2026-12-14
(PR #2634, ``scripting_best_practices.md`` § "Building Lifecycle Effect Gotchas"): the firm's ``company`` block set to
k, then the government's ``country`` block set to G - k. Each block sets its owner's count and the level follows, so
the building keeps its level, staff, methods and cash.

``type``, ``levels`` and ``building`` take literals only, so the move is generated: a branch a firm type and a building
type, calling one parameterized effect whose ladders write the literal counts.

The firm may already own levels of the building. Its count C and the government's G are read in two calls (the brief's
Addendum; the probe in ``docs/testing/probes/pa_two_call/`` passed on 2026-12-14): set the firm's block to 1 and read
the level, C = L0 - L1 + 1, then the same for the government, before the two blocks are written as C + k and G - k.
The staff, methods and cash came back whole through the shrink and the restore in one effect.

What it writes:

* Build Works (the brief's Feature 2, ``private_actors.md`` § Build Works): ``te_pa_gen_wk_pick`` (company scope, the
  firm at its turn: for each of its types in order, ``te_pa_wk_try`` looks for a site, a rural type also in the
  home's unincorporated states) and ``te_pa_gen_wk_place`` (company scope, the works done: ``te_pa_wk_place_at`` for
  the firm's type and the works' building type, in the works' state).
* ``common/scripted_effects/te_pa_gen_pz_effects.txt``: ``te_pa_gen_pz_scan`` (country scope: a firm type's branch
  lists, for each of its types, the country's states where the site is eligible, ``te_pa_pz_line_new``),
  ``te_pa_gen_pz_give`` (country scope: the line's firm type and building type, by number, to ``te_pa_pz_move``),
  ``te_pa_pz_firm_to = { TYPE B }`` (the firm's count, 0 to ``F_MAX``, from root's ``te_pa_pz_fc``) and
  ``te_pa_pz_gov_to = { B }`` (the government's, 0 to ``G_MAX``, from root's ``te_pa_pz_gc``).
* ``common/script_values/te_pa_gen_pz_values.txt``: ``te_pa_pz_f_max``, ``te_pa_pz_g_max``.
* ``common/customizable_localization/te_pa_gen_pz_custom_loc.txt``: ``te_pa_pz_bt_name``, a building type's name from
  its number (``var:te_pa_pz_bt`` on a line or a ledger entry).

Which building types: each firm type's types that are not a company flagship (``Sector.plain``), less ``EXCLUDED``
(megastructures, the construction sector, and what Batched Private Investment leaves out). A building type in a
megastructure group stops the generator unless it is excluded.

Re-runs on every full ``/reload``; ``test_pa_privatize.py`` fails CI when the files are stale.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
for p in (ROOT, ROOT / "scripts" / "generators"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

import gen_batch_investment  # noqa: E402
import gen_private_actors as gpa  # noqa: E402

EFFECTS_OUT = Path("common/scripted_effects/te_pa_gen_pz_effects.txt")
VALUES_OUT = Path("common/script_values/te_pa_gen_pz_values.txt")
CUSTOM_LOC_OUT = Path("common/customizable_localization/te_pa_gen_pz_custom_loc.txt")

# The firm's block's literal counts (the firm holds at most this many levels of the building after a transfer, so a
# site where its country's private investors hold F_MAX or more can't be offered) and the government's (a site where the
# government holds more can't be offered: what it keeps could not be written). Raised from 100 and 200 to 1,000 on
# 2026-12-15. create_building's add_ownership sets an owner's count rather than adding to it, so a count can't be built
# from smaller steps: each count is one literal else_if. The two effects take $TYPE$/$B$, so the engine expands the whole
# chain at every call site (about 660 firm/building pairs, two or three calls each) when it loads the database. 10,000
# (PR #2647; the owner: levels above 1,000 are not unheard of) hung the game at startup before the main menu, so keep
# F_MAX times the call sites small, and time a launch after raising it.
F_MAX = 1000
G_MAX = 1000

# Building types a firm's sector lists that are never privatized, and why.
EXCLUDED = {
    "building_construction_sector": "the construction sector, which the construction market runs (construction.md)",
    "building_antimatter_engine": "a megastructure",
    "building_mind_upload_nexus": "a megastructure (a canal's cost, built once)",
    "building_nanofabrication_center": "a megastructure (a canal's cost, built once)",
    "building_space_elevator": "a megastructure (a canal's cost, built once)",
    **{b: f"Batched Private Investment's: {why}" for b, why in gen_batch_investment.EXCLUDED.items()},
}

# Building groups whose types may also be built in an unincorporated home state (Build Works' third tier of sites).
RURAL_ROOTS = {"bg_extraction", "bg_agriculture", "bg_plantations", "bg_ranching"}

HEADER = """\
# AUTO-GENERATED by scripts/generators/gen_pa_privatize.py - do not edit manually.
# Private Actors' Directed Privatization (docs/systems/mod_systems/private_actors.md § Directed Privatization).
"""


def sectors_and_buildings(state):
    data = gpa.Data.from_state(state)
    sectors = gpa.build_sectors(data)
    out = []
    for s in sectors:
        types = []
        for b in s.plain:
            if b in EXCLUDED:
                continue
            if any("megastructure" in g for g in data.group_chain(b)):
                raise ValueError(f"{b} is in a megastructure group: add it to gen_pa_privatize.EXCLUDED")
            types.append(b)
        if types:
            out.append((s.company, tuple(types)))
    buildings = sorted({b for _, types in out for b in types})
    rural = {b for b in buildings if RURAL_ROOTS & set(data.group_chain(b))}
    return out, buildings, rural


def render_effects(firms, buildings, rural=frozenset()) -> str:
    index = {b: n for n, b in enumerate(buildings, start=1)}
    lines = [HEADER]
    lines += gpa._comment(
        "Country scope (ROOT and scope:te_pa_home the government), scope:te_pa_act_firm the firm: for each of its "
        "building types, a line (te_pa_pz_line_new) for every state of the country where te_pa_pz_site_seen holds "
        "(the government owns a level there); te_pa_pz_line_new marks one te_pa_pz_site_ok refuses, shown grayed "
        "with the reason.")
    lines += ["te_pa_gen_pz_scan = {"]
    for n, (company, types) in enumerate(firms):
        word = "if" if n == 0 else "else_if"
        lines += [f"\t{word} = {{", f"\t\tlimit = {{ scope:te_pa_act_firm = {{ is_company_type = company_type:{company} }} }}"]
        for b in types:
            lines += ["\t\tevery_scope_state = {",
                      f"\t\t\tlimit = {{ te_pa_pz_site_seen = {{ B = {b} }} }}",
                      f"\t\t\tte_pa_pz_line_new = {{ B = {b} N = {index[b]} }}",
                      "\t\t}"]
        lines += ["\t}"]
    lines += ["}", ""]
    lines += gpa._comment(
        "Country scope (ROOT and scope:te_pa_home the government), scope:te_pa_act_firm the firm, scope:te_pa_pz_st "
        "the line's state, var:te_pa_pz_bt_n the line's building type by number: te_pa_pz_move for that firm type "
        "and building type, in the state. A building type the firm's type does not list moves nothing.")
    lines += ["te_pa_gen_pz_give = {"]
    for n, (company, types) in enumerate(firms):
        word = "if" if n == 0 else "else_if"
        lines += [f"\t{word} = {{", f"\t\tlimit = {{ scope:te_pa_act_firm = {{ is_company_type = company_type:{company} }} }}"]
        for m, b in enumerate(types):
            inner = "if" if m == 0 else "else_if"
            lines += [f"\t\t{inner} = {{ limit = {{ var:te_pa_pz_bt_n ?= {index[b]} }} "
                      f"scope:te_pa_pz_st = {{ te_pa_pz_move = {{ TYPE = {company} B = {b} }} }} }}"]
        lines += ["\t}"]
    lines += ["}", ""]
    lines += gpa._comment(
        "State scope (the line's state), ROOT and scope:te_pa_home the government, from te_pa_pz_move: the firm's "
        f"block set to root's te_pa_pz_fc (0 to {F_MAX}). Each block sets its owner's count and the level follows "
        "(read in game, 2026-12-14).")
    lines += ["te_pa_pz_firm_to = {"]
    for k in range(0, F_MAX + 1):
        word = "if" if k == 0 else "else_if"
        lines += [f"\t{word} = {{ limit = {{ root.var:te_pa_pz_fc ?= {k} }} create_building = {{ building = $B$ "
                  f"add_ownership = {{ company = {{ type = $TYPE$ country = scope:te_pa_home levels = {k} }} }} }} }}"]
    lines += ["}", ""]
    lines += gpa._comment(
        f"The same for the government's block, from root's te_pa_pz_gc (0 to {G_MAX}).")
    lines += ["te_pa_pz_gov_to = {"]
    for g in range(0, G_MAX + 1):
        word = "if" if g == 0 else "else_if"
        lines += [f"\t{word} = {{ limit = {{ root.var:te_pa_pz_gc ?= {g} }} create_building = {{ building = $B$ "
                  f"add_ownership = {{ country = {{ country = scope:te_pa_home levels = {g} }} }} }} }}"]
    lines += ["}", ""]
    lines += gpa._comment(
        "Company scope, the firm at its turn (scope:te_pa_home its country): Build Works' site search, its types in "
        "the sector's order, the first with a site winning (te_pa_wk_try; R = yes for a rural type, which may also "
        "go to an unincorporated home state).")
    lines += ["te_pa_gen_wk_pick = {"]
    for n, (company, types) in enumerate(firms):
        word = "if" if n == 0 else "else_if"
        lines += [f"\t{word} = {{", f"\t\tlimit = {{ is_company_type = company_type:{company} }}"]
        for b in types:
            r = "yes" if b in rural else "no"
            lines += [f"\t\tte_pa_wk_try = {{ B = {b} N = {index[b]} R = {r} }}"]
        lines += ["\t}"]
    lines += ["}", ""]
    lines += gpa._comment(
        "Company scope, the firm, its works done (scope:te_pa_home its country, scope:te_pa_wk_s the works' state, "
        "var:te_pa_wk_bt the building type by number): te_pa_wk_place_at for its type and that building type.")
    lines += ["te_pa_gen_wk_place = {"]
    for n, (company, types) in enumerate(firms):
        word = "if" if n == 0 else "else_if"
        lines += [f"\t{word} = {{", f"\t\tlimit = {{ is_company_type = company_type:{company} }}"]
        for m, b in enumerate(types):
            inner = "if" if m == 0 else "else_if"
            lines += [f"\t\t{inner} = {{ limit = {{ var:te_pa_wk_bt ?= {index[b]} }} "
                      f"scope:te_pa_wk_s = {{ te_pa_wk_place_at = {{ TYPE = {company} B = {b} }} }} }}"]
        lines += ["\t}"]
    lines += ["}"]
    return "\n".join(lines) + "\n"


def render_values() -> str:
    return HEADER + (
        "# The firm's block's literal counts: the firm holds at most this many levels of a building after a transfer.\n"
        f"te_pa_pz_f_max = {F_MAX}\n"
        "# The government's block's: a site where the government holds more levels is not listed.\n"
        f"te_pa_pz_g_max = {G_MAX}\n")


def render_custom_loc(buildings) -> str:
    lines = [HEADER, "# A building type's name from its number (var:te_pa_pz_bt on a line or a ledger entry).",
             "te_pa_pz_bt_name = {", "\ttype = container", "\trandom_valid = no"]
    for n, b in enumerate(buildings, start=1):
        lines += ["\ttext = {", f"\t\ttrigger = {{ var:te_pa_pz_bt ?= {n} }}", f"\t\tlocalization_key = {b}", "\t}"]
    lines += ["\ttext = {", f"\t\tlocalization_key = {gpa.BUILDING_UNKNOWN_KEY}", "\t}", "}"]
    return "\n".join(lines) + "\n"


def plan_outputs(state) -> dict[Path, str]:
    firms, buildings, rural = sectors_and_buildings(state)
    return {
        EFFECTS_OUT: render_effects(firms, buildings, rural),
        VALUES_OUT: render_values(),
        CUSTOM_LOC_OUT: render_custom_loc(buildings),
    }


def regenerate(mod_state=None, *, root: Path = ROOT, dry_run: bool = False) -> dict:
    """Post-load entry point (server/post_load.py's POST_LOAD_REGENERATORS) and CLI body. Writes a file only when its
    content changed, with one UTF-8 BOM."""
    if mod_state is None:
        mod_state = gpa.load_state(root)
    changed = []
    for relative, text in plan_outputs(mod_state).items():
        target = root / relative
        expected = text.encode("utf-8-sig")
        if not target.exists() or target.read_bytes() != expected:
            changed.append(str(relative))
            if not dry_run:
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(expected)
    return {"changed": bool(changed), "changed_files": changed}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--dry-run", action="store_true", help="report what would change; write nothing")
    mode.add_argument("--check", action="store_true", help="exit 1 if any output is stale")
    args = parser.parse_args(argv)
    result = regenerate(dry_run=args.dry_run or args.check)
    verb = "stale" if args.check else "would write" if args.dry_run else "wrote"
    for path in result["changed_files"]:
        print(f"{verb}: {path}")
    if not result["changed"]:
        print("private actors privatization: current")
    return int(args.check and result["changed"])


if __name__ == "__main__":
    raise SystemExit(main())
