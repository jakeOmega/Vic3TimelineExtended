#!/usr/bin/env python3
"""What each busy thread of a hung load was building, in stack order, nearest the top first.

    read_dump.py <repo checkout> <dump> [<dump>.busy.txt]

Prints each thread's place in the exe and the mod scripted effects and triggers its stack points at. One thread whose
list holds the same name twice with others between is the fault this check is about."""
import re
import struct
import sys
from pathlib import Path

REPO = Path(sys.argv[1])
sys.path.insert(0, str(REPO / "scripts/analysis"))
import crash_stack_strings as css  # noqa: E402

dump = css.Minidump(sys.argv[2])
busy_file = Path(sys.argv[3] if len(sys.argv) > 3 else sys.argv[2] + ".busy.txt")
busy = {int(ln.split()[0]): ln.split()[1] for ln in busy_file.read_text(encoding="utf-8-sig").split("\n") if ln.strip()} if busy_file.exists() else {}
names = css.mod_script_names(str(REPO))
word = re.compile(rb"[A-Za-z_][A-Za-z0-9_.]{4,}")


def text_at(addr, n=200):
    """Names starting at `addr`, or at the text a string object there points at."""
    for at in (addr, *(struct.unpack("<Q", p) for p in [dump.read(addr, 8) or b""] if len(p) == 8)):
        at = at[0] if isinstance(at, tuple) else at
        m = word.match(dump.read(at, n) or b"")
        if m:
            return m.group(0).decode()
    return None


rva = dump.streams[3][0][1]
for i in range(struct.unpack_from("<I", dump.b, rva)[0]):
    tid, _s, _c, _p, _teb, _start, _size, _at, _csize, ctx = struct.unpack_from("<IIIIQQIIII", dump.b, rva + 4 + 48 * i)
    if busy and tid not in busy:
        continue
    rsp = struct.unpack_from("<Q", dump.b, ctx + 0x98)[0]
    rip = struct.unpack_from("<Q", dump.b, ctx + 0xF8)[0]
    where = dump.module_at(rip)
    # By its address: the game's dump leaves the stack's own file offset in the thread's entry at 0.
    region = next((m for m in dump.memory if m[0] <= rsp < m[0] + m[1]), None)
    stack = dump.b[region[2] + rsp - region[0]:region[2] + region[1]] if region else b""
    print(f"thread {tid}, {busy.get(tid, '?')} cores, at {where[1]}+{rip - where[0]:#x}" if where else f"thread {tid}, at {rip:#x}")
    previous = None
    for o in range(0, len(stack) - 7, 8):
        value = struct.unpack_from("<Q", stack, o)[0]
        if value < 0x10000:
            continue
        name = text_at(value)
        if name in names and name != previous:
            print(f"  {o:7} {name}")
            previous = name
