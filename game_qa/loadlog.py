"""What a session keeps of its game's load: whether the copy of the logs begins at the launch, and the GUI errors the
game logged while it loaded (#2254).

The game parses the `.gui` files first of all and logs what it refuses there once, as the first lines of `error.log`.
A session that began to follow the log once the console answered met a log that had already rotated, so its copy began
minutes into the load and a check read a `.gui` file with a refused binding as clean. The session follows both logs
from the launch now and hands each line to `LoadLog`, whose `report` goes into `start`'s reply.
"""
from __future__ import annotations

import re
from collections.abc import Iterable, Sequence
from pathlib import Path

from game_qa.gui_preview import rev_in
from game_qa.loadwatch import HANG_POINT
from game_qa.logtail import GAP_MARKER

GUI_LISTED = 20         # GUI errors listed in the reply; the rest are counted
_GUI_FILE = re.compile(r"\b(gui/[\w./-]+\.gui)\b")
_SOURCES = ("[pdx_data_factory.cpp", "[pdx_gui_factory.cpp")
_INVALID = "is not a valid widget/type/property"
_STAMP = re.compile(r"^\[\d{2}:\d{2}:\d{2}\]")
LATE = ("the session's copy of error.log does not reach back to the launch (%s), so a GUI error the game logged while it "
        "loaded may be missing from it: a clean copy does not clear a .gui change")


class LoadLog:
    """Fed the lines of `error.log` and `debug.log` as the game loads, in order."""

    def __init__(self) -> None:
        self.lines = {"error.log": 0, "debug.log": 0}
        self.gaps = 0
        self.game_rules_line = False        # logged early in every load: a copy without it began after it
        self._errors: dict[str, int] = {}   # a GUI error's text (its cause's before it) -> how often
        self._files: dict[str, str] = {}    # the same text -> the .gui file it names
        self._unplaced = 0                  # refused bindings with no file named after them
        self._cause: str | None = None      # a pdx_data_factory line, waiting for the line that names its file

    def feed(self, name: str, lines: Sequence[str]) -> None:
        self.lines[name] += sum(1 for line in lines if line != GAP_MARKER)
        self.gaps += sum(1 for line in lines if line == GAP_MARKER)
        if name == "error.log":
            for line in lines:
                self._error(line)

    def _error(self, line: str) -> None:
        if HANG_POINT.search(line):
            self.game_rules_line = True
        text = _STAMP.sub("", line.strip(), count=1)
        if rev_in(text) is not None:
            return                          # the preview wrapper's own token
        cause, self._cause = self._cause, None
        if text.startswith(_SOURCES) or _INVALID in text:
            named = _GUI_FILE.search(text)
            if named:
                whole = "%s | %s" % (cause, text) if cause else text
                self._errors[whole] = self._errors.get(whole, 0) + 1
                self._files[whole] = named[1]
                return
            self._cause = text
        if cause:
            self._unplaced += 1

    def report(self, mod_folders: Iterable[Path]) -> dict:
        """`{"load_log": ..., "gui_load_errors": [...]}`. An error is listed when its file is one of `mod_folders`'
        (a vanilla file's own errors are counted in `load_log.gui_errors_elsewhere`)."""
        folders = [Path(folder) for folder in mod_folders]
        ours, elsewhere = [], self._unplaced + (self._cause is not None)
        for text, count in self._errors.items():
            if any((folder / self._files[text]).is_file() for folder in folders):
                ours.append({"file": self._files[text], "text": text, "count": count})
            else:
                elsewhere += count
        log: dict = {"lines": dict(self.lines), "gaps": self.gaps, "from_launch": self.late is None}
        if self.late is not None:
            log["note"] = LATE % self.late
        if elsewhere:
            log["gui_errors_elsewhere"] = elsewhere
        if len(ours) > GUI_LISTED:
            log["gui_errors_not_listed"] = len(ours) - GUI_LISTED
        return {"load_log": log, "gui_load_errors": ours[:GUI_LISTED]}

    @property
    def late(self) -> str | None:
        """Why the copy cannot be held to begin at the launch, or None."""
        if self.gaps:
            return "lines were lost to the log's rotation"
        if not self.game_rules_line:
            return "it lacks the game-rules line every load logs early"
        return None
