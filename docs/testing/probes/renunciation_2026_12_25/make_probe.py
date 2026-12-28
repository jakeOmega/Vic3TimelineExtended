#!/usr/bin/env python3
"""Write the probe's variant folder: a widget that asks the engine whether the played country may start each play.

    python3 docs/testing/probes/renunciation_2026_12_25/make_probe.py BUILD_FOLDER OUT_FOLDER

BUILD_FOLDER is qa_build_variant.py's, whose metadata is copied; load OUT_FOLDER after it. In the game, open it with
`console "gui.createwidget gui/te_qa_rw.gui te_qa_rw"` and shut it with `console "gui.clearwidgets"`. The countries, the
state and the play it reads are variables the setups put on the played country.
"""
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
COUNTRIES = ("te_qa_c1", "te_qa_c2", "te_qa_c3")
STATE = "te_qa_s1"
# Started against a state; the rest are asked against each country
ON_STATE = ("dp_conquer_state", "dp_return_state", "dp_take_treaty_port", "dp_te_seize_strait")
ON_COUNTRY = (
    "dp_open_market", "dp_regime_change", "dp_ban_slavery", "dp_contain_threat", "dp_make_tributary", "dp_make_dominion",
    "dp_make_protectorate", "dp_annex_subject", "dp_reduce_autonomy", "dp_independence", "dp_increase_autonomy",
    "dp_leave_power_bloc", "dp_join_power_bloc", "dp_force_nationalization", "dp_give_foreign_investment_rights",
    "dp_humiliation", "dp_unify_germany", "dp_leadership_germany", "dp_leadership_scandinavia", "dp_te_colonial_war",
    "dp_default_treaty_article",
)


def var(name: str, kind: str) -> str:
    return f"GetPlayer.MakeScope.Var('{name}').Get{kind}"


def cell(target: str, kind: str) -> str:
    ask = f"IsValid(DiplomaticPlayType.GetStartCommand{kind}(GetPlayer.Self, {target}.Self))"
    return (f'\t\t\twidget = {{\n\t\t\t\tsize = {{ 60 22 }}\n\t\t\t\ttooltip = "[DiplomaticPlayType.GetStartTooltip{kind}'
            f'(GetPlayer.Self, {target}.Self)]"\n'
            f'\t\t\t\ttextbox = {{ visible = "[{ask}]" autoresize = yes raw_text = "#G YES#!" }}\n'
            f'\t\t\t\ttextbox = {{ visible = "[Not({ask})]" autoresize = yes raw_text = "#R no#!" }}\n\t\t\t}}\n')


def label(text: str, width: int = 260) -> str:
    return f'\t\t\ttextbox = {{ size = {{ {width} 22 }} raw_text = "{text}" align = left|nobaseline }}\n'


def line(body: str, context: str = "") -> str:
    data = f'\t\t\tdatacontext = "[{context}]"\n' if context else ""
    return f"\t\tflowcontainer = {{\n\t\t\tdirection = horizontal\n{data}{body}\t\t}}\n"


def reason(play: str, kind: str, name: str) -> str:
    target = var(name, kind)
    return (f'\t\ttextbox = {{\n\t\t\tdatacontext = "[GetDiplomaticPlayType(\'{play}\')]"\n\t\t\tautoresize = yes\n'
            f'\t\t\tmultiline = yes\n\t\t\tmaximumsize = {{ 620 330 }}\n'
            f'\t\t\ttext = "[DiplomaticPlayType.GetStartTooltip{kind}(GetPlayer.Self, {target}.Self)]"\n\t\t}}\n')


def side(which: str) -> str:
    may = f"DiplomaticPlay.CanSupport{which}(GetPlayer)"
    return (f'\t\ttextbox = {{ visible = "[{may}]" autoresize = yes raw_text = "Support {which}: #G YES#!" }}\n'
            f'\t\ttextbox = {{ visible = "[Not({may})]" autoresize = yes raw_text = "Support {which}: #R no#!" }}\n'
            f'\t\ttextbox = {{ autoresize = yes multiline = yes maximumsize = {{ 620 200 }} '
            f'text = "[DiplomaticPlay.GetCanSwayCountryDesc(GetPlayer.Self, DiplomaticPlay.Get{which})]" }}\n')


def panel(name: str, x: int, body: str, context: str = "") -> str:
    data = f'\tdatacontext = "[{context}]"\n' if context else ""
    return (f'widget = {{\n\tname = "{name}"\n\tsize = {{ 100% 100% }}\n\tlayer = top\n\talwaystransparent = yes\n{data}'
            f"\tflowcontainer = {{\n\t\tposition = {{ {x} 60 }}\n\t\tdirection = vertical\n\t\tspacing = 2\n"
            f"\t\tignoreinvisible = yes\n\t\tusing = Window_Background\n\t\tmargin = {{ 40 30 }}\n{body}\t}}\n}}\n")


def gui() -> str:
    head = line(label("play") + "".join(label(f"[{var(c, 'Country')}.GetNameNoFormatting]", 60) for c in COUNTRIES))
    rows = "".join(line(label(p) + "".join(cell(var(c, "Country"), "Country") for c in COUNTRIES),
                        f"GetDiplomaticPlayType('{p}')") for p in ON_COUNTRY)
    rows += "".join(line(label(f"{p} (state)") + cell(var(STATE, "State"), "State"), f"GetDiplomaticPlayType('{p}')")
                    for p in ON_STATE)
    return (panel("te_qa_rw", 420, head + rows)
            + panel("te_qa_rw_why", 900, reason("dp_conquer_state", "State", STATE)
                    + reason("dp_leadership_germany", "Country", "te_qa_c1"))
            + panel("te_qa_rw_free", 900, reason("dp_independence", "Country", "te_qa_c1"))
            + panel("te_qa_rw_join", 420, side("Initiator") + side("Target"), var("te_qa_play", "DiplomaticPlay")))


def known() -> set[str]:
    mod = ROOT / "common/diplomatic_plays"
    names = set(re.findall(r"^(dp_\w+) = \{", "\n".join(p.read_text("utf-8-sig") for p in mod.glob("*.txt")), re.M))
    text = (ROOT / "vanilla_parsed/common/diplomatic_plays.json").read_text("utf-8")
    return names | set(re.findall(r'"(dp_\w+)"', text))


def main(build: Path, out: Path) -> None:
    missing = sorted(set(ON_STATE + ON_COUNTRY) - known())
    if missing:
        raise SystemExit(f"no such play: {missing}")
    if out.exists():
        raise SystemExit(f"{out} is there already: name a new folder")
    (out / "gui").mkdir(parents=True)
    (out / "gui/te_qa_rw.gui").write_bytes(b"\xef\xbb\xbf" + gui().encode("utf-8"))
    (out / ".metadata").mkdir()
    shutil.copy(build / ".metadata/metadata.json", out / ".metadata/metadata.json")
    print(f"{out}: te_qa_rw, te_qa_rw_why, te_qa_rw_free, te_qa_rw_join")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    main(Path(sys.argv[1]), Path(sys.argv[2]))
