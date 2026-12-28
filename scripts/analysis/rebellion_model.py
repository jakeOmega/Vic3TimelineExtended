"""A monthly model of one rebellion (docs/systems/mod_systems/rebellions.md).

Prints how each answer ends for a movement's activism, its armed wing, the seat's ground and the help it gets from
abroad. test_rebellions.py holds the figures below to common/script_values/te_rebellion_values.txt and the table to the
design's, so a change of balance is tried here first.

The movement's activism drifts toward its base plus what the rebellion adds, as the engine's does, and starts a civil
war at 1. Left out: an organization's own politics (Mobilization, its stage, its terms), and that the script rounds each
term of the Ground Held to a whole number.

Usage: python3 scripts/analysis/rebellion_model.py [--ai]
"""
import argparse

START = 25
UP, DOWN = 2.5, 1.5
PUSH, PUSH_MOST = 0.07, 1  # what comes from abroad takes off DOWN
ANGER, ARMS = 20, 0.75
OFF_BASE, OFF_COLUMNS, OFF_VILLAGES = 10, 45, 60
TIRED_FROM, TIRED = 36, 0.25
HELD_ACT = 0.0015
FADE = 0.0075
FULL_AFTER = 24
BUILD_MONTHS = 10
REACH_MIN = 0.3
SPREAD_AT, DRAW_BACK_AT = 40, 25
BEATEN_AT, BEATEN_FOR, BEATEN_AGE = 10, 3, 12
CALM_AT, CALM_FOR = 0.4, 6
AI_KEEPS, AI_FROM = 36, 3
WAR_LOOMS = 0.98  # the forecast says a civil war is a risk
AI_RELIEF, AI_ONE_CAMPAIGN, AI_VILLAGES = 0.65, 5, 0.97
AI_PUSH = 0.025  # what the pace from abroad adds to the activism the AI expects of villages
# activism an answer adds at once, and after two years
ACT = {"hold": (0, 0), "relief": (-0.05, -0.25), "columns": (0.06, 0.18), "villages": (0.03, 0.10)}
# outside the script: the engine's drift a month, a spread rebellion's Reach, the wing's growth and a Sweep's cut
DRIFT, SPREAD_REACH, WING_GROWTH, SWEEP_CUT = 0.043, 0.6, 10 / 12, 40 / 6

CASES = [(base, *case) for base in (0.6, 0.75, 0.85) for case in ((15, 5, 0), (30, 10, 0), (45, 15, 15))]


def clamp(value, low, high):
    return max(low, min(high, value))


def drive(anger, wing, ground, month):
    return ANGER * anger + ARMS * wing + ground - TIRED * max(0, month - TIRED_FROM)


def ai_answer(base, forces, abroad, reach):
    """te_reb_ai_month for a country that can pay and a movement with no organization."""
    if forces + abroad - OFF_BASE - OFF_COLUMNS * reach <= AI_ONE_CAMPAIGN:
        return "columns"
    if base <= AI_RELIEF:
        return "relief"
    villages = max(0, forces + abroad / 2 - OFF_BASE - OFF_VILLAGES * reach)
    return "villages" if base + ACT["villages"][1] + HELD_ACT * villages + AI_PUSH * push(abroad) < AI_VILLAGES else "hold"


def push(abroad):
    return min(PUSH_MOST, PUSH * abroad)


def run(case, reach, answer, sweeps=False, years=12):
    """(end, years, times the AI changed its answer): beaten, calm, war or the Ground Held at the end."""
    base, full_wing, ground, abroad = case
    ai = answer == "ai"
    anger, wing, held, act = base, full_wing, START, 0
    since = built = low = calm = changes = 0
    spread = False
    look = AI_FROM
    if ai:
        answer = "hold"
    for month in range(1, years * 12 + 1):
        now_reach = max(REACH_MIN, reach * (SPREAD_REACH if spread else 1))
        if ai and month == look:
            look += AI_KEEPS
            new = ai_answer(anger - act - HELD_ACT * held, drive(anger, wing, ground, month), abroad, now_reach)
            if new != answer:
                changes += 1
                answer, since = new, 0
        since = min(FULL_AFTER, since + 1)
        built = clamp(built + (1 if answer == "villages" else -1), 0, BUILD_MONTHS)
        at_once, after = ACT[answer]
        goal = at_once + (after - at_once) * since / FULL_AFTER
        fades = abs(goal) < abs(act) or goal * act < 0
        act = act + clamp(goal - act, -FADE, FADE) if fades else goal
        off = OFF_BASE
        if answer == "columns":
            off += OFF_COLUMNS * now_reach
        elif answer == "villages" and built >= BUILD_MONTHS:
            off += OFF_VILLAGES * now_reach
        wing = max(0, wing - SWEEP_CUT) if sweeps and month % 24 in range(6, 12) else min(full_wing, wing + WING_GROWTH)
        help_abroad = abroad / 2 if built >= BUILD_MONTHS else abroad
        heading = clamp(drive(anger, wing, ground, month) + help_abroad - off, 0, 100)
        held = max(0, held + clamp(heading - held, push(help_abroad) - DOWN, UP))
        spread = held >= SPREAD_AT or (spread and held >= DRAW_BACK_AT)
        anger += clamp(base + act + HELD_ACT * held - anger, -DRIFT, DRIFT)
        if anger >= 1:
            return "war", month / 12, changes
        low = low + 1 if held <= BEATEN_AT else 0
        calm = calm + 1 if anger < CALM_AT else 0
        if low >= BEATEN_FOR and month >= BEATEN_AGE:
            return "beaten", month / 12, changes
        if calm >= CALM_FOR:
            return "calm", month / 12, changes
    return "held", held, changes


def forecast(answer, anger, act, held, forces, abroad, reach, month, since=0):
    """The panel's word on an answer (te_reb_fc_*): war, beaten, calm or lasts, two years on. forces is the drive
    before the rebels tire; since, the months already spent under this answer."""
    base = anger - act - HELD_ACT * held
    at_once, after = ACT[answer]
    off = OFF_BASE + {"columns": OFF_COLUMNS, "villages": OFF_VILLAGES}.get(answer, 0) * reach
    help_abroad = abroad / 2 if answer == "villages" else abroad
    down = DOWN - push(help_abroad)
    heading = (forces - TIRED * max(0, month + FULL_AFTER - TIRED_FROM) + after * ANGER
               + help_abroad - off)
    months = FULL_AFTER - BUILD_MONTHS if answer == "villages" else FULL_AFTER
    then = clamp(clamp(heading, held - down * months, held + UP * FULL_AFTER), 0, 100)
    # a rebellion that is beaten sooner angers its movement for less long
    needs = FULL_AFTER
    if then <= BEATEN_AT:
        needs = max((held - BEATEN_AT) / down + BEATEN_FOR + (BUILD_MONTHS if answer == "villages" else 0),
                    BEATEN_AGE - month)
    months_of_it = clamp(since + needs, 0, FULL_AFTER)
    anger_then = base + at_once + (after - at_once) * months_of_it / FULL_AFTER + HELD_ACT * then
    word = ("war" if anger_then >= WAR_LOOMS else "beaten" if then <= BEATEN_AT else "calm" if anger_then < CALM_AT
            else "lasts")
    return word, then, anger_then


def cell(result):
    end, figure, _ = result
    return {"war": f"civil war in {figure:.0f}", "beaten": f"{figure:.0f}", "calm": f"calm in {figure:.0f}",
            "held": f"{figure:.0f} held"}[end]


def table(reach=0.6):
    """The design's table: a line for each case, (its figures, six ends)."""
    return [(case, [cell(run(case, reach, a)) for a in ACT]
             + [cell(run(case, reach, a, sweeps=True)) for a in ("columns", "villages")]) for case in CASES]


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--ai", action="store_true", help="what the AI's own choices come to, at three Reaches")
    args = parser.parse_args()
    if args.ai:
        for case in CASES:
            results = [run(case, reach, "ai") for reach in (0.3, 0.6, 1)]
            print(case, *(f"{cell(r)} ({r[2]} changes)" for r in results), sep=" | ")
        return
    print("activism, wing, ground, abroad", *ACT, "columns, Sweeps", "villages, Sweeps", sep=" | ")
    for case, cells in table():
        print(", ".join(map(str, case)), *cells, sep=" | ")


if __name__ == "__main__":
    main()
