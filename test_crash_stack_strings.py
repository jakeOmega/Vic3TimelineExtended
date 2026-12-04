"""Tests for scripts/analysis/crash_stack_strings.py's nested faults.

When the game's crash reporter faults while handling the game's own crash, the
crash folder is left with an empty meta.yml and Windows writes a dump whose
exception is the reporter's. The game's fault is still on that thread's stack:
Windows saved its CONTEXT and EXCEPTION_RECORD there before running the
handler. `nested_faults` finds that pair; these tests build a small minidump
with one and check it is found, and that look-alikes are not.
"""
from __future__ import annotations

import contextlib
import io
import os
import struct
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "scripts", "analysis"))
import crash_stack_strings as css  # noqa: E402

EXE_BASE = 0x7FF74A110000
EXE_SIZE = 0x612F000
STACK_START = 0x4F2EFFDE70  # the crashed thread's rsp: the stack region starts there
STACK_SIZE = 0x2190
REPORTER_RVA = 0x440031D  # both faults at the same allocator site, as on 2026-12-04
GAME_RVA = 0x440031D
CONTEXT_AT = 0x1110  # offsets into the stack region
RECORD_AT = CONTEXT_AT + 0x4F0  # where Windows put it on 2026-12-04
GAME_RSP = STACK_START + 0x1840


def context(rip: int, rsp: int, flags: int = 0x10005F) -> bytes:
    """An AMD64 CONTEXT: ContextFlags at 0x30, Rsp at 0x98, Rip at 0xF8."""
    ctx = bytearray(css.CONTEXT_SIZE)
    struct.pack_into("<I", ctx, 0x30, flags)
    struct.pack_into("<Q", ctx, 0x98, rsp)
    struct.pack_into("<Q", ctx, 0xF8, rip)
    return bytes(ctx)


def record(code: int, address: int, params: tuple = ()) -> bytes:
    """An EXCEPTION_RECORD: code, flags, chained record, address, count, parameters."""
    rec = bytearray(32 + 8 * 15)
    struct.pack_into("<IIQQI", rec, 0, code, 0, 0, address, len(params))
    for i, p in enumerate(params):
        struct.pack_into("<Q", rec, 32 + 8 * i, p)
    return bytes(rec)


def game_stack(with_context: bool = True, context_rip: int | None = None) -> bytes:
    """The crashed thread's stack: the game's own fault saved partway up."""
    stack = bytearray(STACK_SIZE)
    rip = EXE_BASE + GAME_RVA
    if with_context:
        stack[CONTEXT_AT:CONTEXT_AT + css.CONTEXT_SIZE] = context(context_rip or rip, GAME_RSP)
    rec = record(0xC0000005, rip, (0, 0x3000028))
    stack[RECORD_AT:RECORD_AT + len(rec)] = rec
    return bytes(stack)


def write_minidump(path: str, stack: bytes, code: int = 0xC0000005, rva: int = REPORTER_RVA,
                   touched: int = 0x3000028) -> None:
    """A minidump with what crash_stack_strings reads: a module list (4), the
    exception (6) with its CONTEXT, and the stack as Memory64 (9)."""
    name = "C:\\Program Files (x86)\\Steam\\steamapps\\common\\Victoria 3\\binaries\\victoria3.exe".encode("utf-16-le")
    header_size, dir_size = 32, 3 * 12
    modules_at = header_size + dir_size
    modules = struct.pack("<I", 1)
    name_at = modules_at + 4 + 108
    modules += struct.pack("<QIIII", EXE_BASE, EXE_SIZE, 0, 0, name_at).ljust(108, b"\0")
    modules += struct.pack("<I", len(name)) + name
    exc_at = modules_at + len(modules)
    ctx_at = exc_at + 168
    exc = bytearray(168)
    struct.pack_into("<IIQQI", exc, 8, code, 0, 0, EXE_BASE + rva, 2)
    struct.pack_into("<QQ", exc, 40, 0, touched)
    struct.pack_into("<II", exc, 160, css.CONTEXT_SIZE, ctx_at)
    ctx = context(EXE_BASE + rva, STACK_START)
    mem_at = ctx_at + len(ctx)
    data_at = mem_at + 16 + 16
    mem = struct.pack("<QQ", 1, data_at) + struct.pack("<QQ", STACK_START, len(stack))
    directory = struct.pack("<III", 4, len(modules), modules_at) + struct.pack("<III", 6, 168, exc_at) \
        + struct.pack("<III", 9, len(mem), mem_at)
    header = struct.pack("<4sIII", b"MDMP", 0xA793, 3, header_size).ljust(header_size, b"\0")
    with open(path, "wb") as fh:
        fh.write(header + directory + modules + bytes(exc) + ctx + mem + stack)


class NestedFaultTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.path = os.path.join(self._tmp.name, "victoria3.exe.49124.dmp")

    def faults(self, stack: bytes):
        write_minidump(self.path, stack)
        return css.nested_faults(css.Minidump(self.path))

    def test_the_game_fault_under_the_reporter_crash_is_found(self):
        (f,) = self.faults(game_stack())
        self.assertEqual((f["code"], f["module"], f["offset"], f["touched"]),
                         (0xC0000005, "victoria3.exe", GAME_RVA, 0x3000028))
        self.assertEqual(f["rsp"], GAME_RSP)
        self.assertEqual(css.describe_fault(f), "EXCEPTION_ACCESS_VIOLATION at rva 0x440031d, touched 0x3000028")

    def test_a_record_without_its_saved_context_is_not_a_fault(self):
        # Stack bytes that only look like a record (a stale copy, data) count only
        # beside the CONTEXT the dispatcher saved with it.
        self.assertEqual(self.faults(game_stack(with_context=False)), [])
        self.assertEqual(self.faults(game_stack(context_rip=EXE_BASE + 0x1234)), [])

    def test_a_stack_with_no_earlier_fault_reports_none(self):
        self.assertEqual(self.faults(bytes(STACK_SIZE)), [])

    def test_the_command_line_names_the_earlier_fault(self):
        write_minidump(self.path, game_stack())
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            css.main([self.path, "--depth", "8"])
        text = out.getvalue()
        self.assertIn("EXCEPTION_ACCESS_VIOLATION at rva 0x440031d", text)
        self.assertIn("an earlier fault on this stack: EXCEPTION_ACCESS_VIOLATION at rva 0x440031d, "
                      f"touched 0x3000028; its frames start at byte {GAME_RSP - STACK_START:,} of --depth", text)


if __name__ == "__main__":
    unittest.main()
