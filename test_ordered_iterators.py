"""Every `ordered_*` iterator names how many elements it runs on.

Without `position`, `min` or `max`, an `ordered_*` effect runs on every element, largest first, so a
`save_scope_as` or `set_variable` inside it ends on the smallest. The Year in Brief named the smallest
giver as the one who gave the most (£392K of £36.4M, the owner's save of 2026-12-13), and eleven other
picks had the same slip. A pick says `max = 1` (or `position = 0`); a pass meant to walk them all says
so in a comment containing "every element" just above it (scripting_best_practices.md,
"`ordered_*` Without `position`, `min` or `max` Runs on Every Element")."""

import glob
import os
import re
import unittest

REPO = os.path.dirname(os.path.abspath(__file__))
OPEN = re.compile(r"\bordered_\w+\s*=\s*\{")
COUNT = re.compile(r"(?<![\w:.])(position|min|max)\s*=")


def _top_level(body):
    """The block's own lines, nested blocks removed."""
    prev = None
    while prev != body:
        prev = body
        body = re.sub(r"\{[^{}]*\}", "", body)
    return body


def _blocks(text):
    for m in OPEN.finditer(text):
        line_start = text.rfind("\n", 0, m.start()) + 1
        if text[line_start:m.start()].lstrip().startswith("#"):
            continue
        i, depth = m.end(), 1
        while depth and i < len(text):
            depth += {"{": 1, "}": -1}.get(text[i], 0)
            i += 1
        yield m.start(), text[m.end():i - 1]


def _strip_comments(text):
    return re.sub(r"#[^\n]*", "", text)


class OrderedIteratorTest(unittest.TestCase):
    def test_every_ordered_iterator_names_its_count(self):
        missing = []
        files = [f for d in ("common", "events") for f in glob.glob(os.path.join(REPO, d, "**", "*.txt"), recursive=True)]
        for path in files:
            with open(path, encoding="utf-8-sig", errors="replace") as f:
                text = f.read()
            for start, body in _blocks(text):
                if COUNT.search(_top_level(_strip_comments(body))):
                    continue
                above = text[:start].split("\n")[-7:]
                if any("every element" in line for line in above):
                    continue
                missing.append("%s:%d" % (os.path.relpath(path, REPO), text.count("\n", 0, start) + 1))
        self.assertEqual(missing, [], "ordered_* with no position, min or max runs on every element, so a save in it "
                                      "ends on the smallest: add max = 1, or a comment saying it walks every element")


if __name__ == "__main__":
    unittest.main()
