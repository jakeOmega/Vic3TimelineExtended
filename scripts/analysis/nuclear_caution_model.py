"""How often an AI wants to join a play against a nuclear power, before and after the mod's fear of nuclear war.

Uses vanilla 1.15.3's NAI defines and the strengths in nuclear_caution_values.txt. Exact, no dice: the
sympathy roll is uniform. It assumes good relations and gives the share of plays in which the wish to join beats
the AI's neutrality; what the other side offers, debt, turmoil and other wars are left out.

    python3 scripts/analysis/nuclear_caution_model.py
"""
import re
from pathlib import Path

VALUES = Path(__file__).resolve().parents[2] / "common/script_values/nuclear_caution_values.txt"
FRIENDLY, GENIAL = 50, 25  # DIPLO_PLAY_RELATIONS_FRIENDLY_FACTOR, _ATTITUDE_GENIAL_FACTOR
SYMPATHY_TARGET, SYMPATHY_INITIATOR, FIRST_GOAL = 40, 20, 10  # the last a guess: the first goal's infamy x 0.75
PARIAH_SYMPATHY = 100
ALLY_TARGET, ALLY_INITIATOR, BLOC_TARGET = 50, 25, 25
# The default strategy's 50 and what each of five common diplomatic strategies adds.
NEUTRALITY = [50 + add for add in (0, 25, 25, 50, 10)]


def strengths():
    text = VALUES.read_text(encoding="utf-8-sig")
    return {k: float(v) for k, v in re.findall(r"^nd_wf_(\w+) = (-?[\d.]+)", text, re.M)}


def share(fixed, fear=0.0, sympathy=SYMPATHY_TARGET):
    spread = sympathy + FIRST_GOAL
    total = 0.0
    for neutral in NEUTRALITY:
        roll = (neutral - fixed + fear) / spread
        total += min(1.0, max(0.0, (1 - roll) / 0.9))
    return total / len(NEUTRALITY)


def cases():
    s = strengths()
    friend = FRIENDLY + GENIAL
    pariah = SYMPATHY_TARGET + PARIAH_SYMPATHY
    return {
        "friend attacked, no pact": (friend, s["fear_no_tie"], SYMPATHY_TARGET),
        "the friend is close to us": (friend, s["fear_close"], SYMPATHY_TARGET),
        "the enemy has under a tenth of our warheads": (friend, s["fear_no_tie"] * s["factor_outgunned"],
                                                         SYMPATHY_TARGET),
        "the enemy is a pariah": (friend, s["fear_no_tie"] * s["factor_pariah"], pariah),
        "bloc partner attacked, no pact": (friend + BLOC_TARGET, s["fear_bloc"], SYMPATHY_TARGET),
        "ally attacked": (friend + ALLY_TARGET, s["fear_bound"], SYMPATHY_TARGET),
        "ally attacked, lukewarm relations": (ALLY_TARGET + GENIAL, s["fear_bound"], SYMPATHY_TARGET),
        "ally started it": (friend + ALLY_INITIATOR, s["fear_attacking_ally"], SYMPATHY_INITIATOR),
        "we have no bomb, no pact": (friend, s["fear_no_tie"] * s["factor_unarmed"], SYMPATHY_TARGET),
    }


def table():
    return {name: (share(fixed, 0, sym), share(fixed, fear, sym)) for name, (fixed, fear, sym) in cases().items()}


if __name__ == "__main__":
    for name, (before, after) in table().items():
        print(f"{name:45} {before:5.0%} -> {after:5.0%}")
