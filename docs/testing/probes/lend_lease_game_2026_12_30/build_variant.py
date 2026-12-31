"""Writes a variant folder that makes the installed mod this branch, with the World War rule read as on.

    python3 build_variant.py <installed mod folder> <variant folder>

The installed folder is only read. The variant holds each game file whose bytes differ from the installed one (the
flattened copies where deploy.sh would ship those), and an empty file for each script file the branch no longer has.
"""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
TOP = ("common", "events", "gui", "gfx", "map_data")
RULE = "common/scripted_triggers/te_rule_setting_triggers.txt"
OLD = "te_world_war_on = {\n\tOR = {\n\t\thas_game_rule = world_war_enabled\n\t\thas_game_rule = world_war_early_unlock\n\t}\n}"


def main():
    installed, out = Path(sys.argv[1]), Path(sys.argv[2])
    if not (installed / ".metadata" / "metadata.json").is_file():
        sys.exit(f"{installed} is not the installed mod")
    if out.exists():
        sys.exit(f"{out} exists: give a folder that doesn't")
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run([sys.executable, str(REPO / "scripts/flatten_scripted_effects.py"), "--out", tmp, "--list"],
                       check=True, stdout=subprocess.DEVNULL)
        ours = {}
        for top in (*TOP, "localization/english"):
            for path in (REPO / top).rglob("*"):
                if path.is_file() and "__pycache__" not in path.parts:
                    ours[path.relative_to(REPO).as_posix()] = path
        for path in Path(tmp).rglob("*"):
            if path.is_file():
                ours[path.relative_to(tmp).as_posix()] = path
        counts = {"written": 0, "emptied": 0}
        for rel, path in sorted(ours.items()):
            data = path.read_bytes()
            if rel == RULE:
                text = data.decode("utf-8-sig").replace("\r\n", "\n")
                if text.count(OLD) != 1:
                    sys.exit(f"{RULE} has changed: te_world_war_on is not where this expects it")
                data = ("\ufeff" + text.replace(OLD, "te_world_war_on = {\n\talways = yes\n}")).encode("utf-8")
            there = installed / rel
            if there.is_file() and there.stat().st_size == len(data) and there.read_bytes() == data:
                continue
            target = out / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
            counts["written"] += 1
        for top in ("common", "events", "gui", "localization/english"):
            for path in (installed / top).rglob("*"):
                rel = path.relative_to(installed).as_posix()
                if path.is_file() and rel not in ours and path.suffix in (".txt", ".gui", ".yml"):
                    target = out / rel
                    target.parent.mkdir(parents=True, exist_ok=True)
                    target.write_bytes(b"\xef\xbb\xbf" + (b"l_english:\n" if path.suffix == ".yml" else b""))
                    counts["emptied"] += 1
    (out / ".metadata").mkdir(parents=True)
    shutil.copy(HERE / "metadata.json", out / ".metadata" / "metadata.json")
    print(counts)


if __name__ == "__main__":
    main()
