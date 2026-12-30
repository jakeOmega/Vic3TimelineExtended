"""Test copy only: log lines inside the main mod's organization effects, which name nobody themselves.

    python3 patch_tree.py REPO      (a throwaway worktree, never a branch to push; run before the mods are built)
"""
import re
import sys
from pathlib import Path

path = Path(sys.argv[1]) / "common/scripted_effects/te_io_effects.txt"
text = path.read_bytes().decode("utf-8")
SAY = "[THIS.GetCountry.GetTagName] date=[TimeKeeper.GetCurrentDate.GetString]"
for effect, scope, word in (("te_io_call", "te_io_att", "call attacker"), ("te_io_call", "te_io_target", "call target"), ("te_io_answer", "te_io_c", "answered"),
                            ("te_io_refuse", "te_io_c", "refused"), ("te_io_leave", "te_io_c", "leaves"), ("te_io_join", "te_io_c", "seated")):
    text, n = re.subn(rf"(?m)^{effect} = \{{\r?\n", lambda m: m[0] + f'\tscope:{scope} ?= {{ debug_log = "TE_AWW org {word} {SAY}" }}\n', text)
    if n != 1:
        raise SystemExit(f"{effect}: {n} matches, not 1")
path.write_bytes(text.encode("utf-8"))
print("patched", path)
