"""Unit tests for modifier_visibility_audit's report rendering.

Run: python3 test_modifier_visibility_audit.py
"""
import os
import tempfile
import unittest

from modifier_visibility_audit import AuditResult, VisibilityFlag, audit, render_report


def _flag(line: int, exemption: dict | None = None) -> VisibilityFlag:
    return VisibilityFlag(
        file="common/static_modifiers/extra_modifiers.txt", line=line,
        modifier="state_construction_mult", value="-0.0001", value_float=-0.0001,
        decimals=0, percent=True, min_visible=0.005, exemption=exemption,
    )


class RenderReportTests(unittest.TestCase):
    def test_report_carries_no_volatile_numbers(self):
        """A reviewed entry prints no line number and Coverage no file or
        registry counts, so the report changes only when the findings do."""
        result = AuditResult(
            flags=[
                _flag(12),
                _flag(371, {"date": "2026-05-06", "rationale": "multiplied by a big number"}),
            ],
            coverage={"files_audited": 320, "modifiers_in_registry_with_decimals": 2738,
                      "registry_hits": 7610},
        )
        report = render_report(result)
        self.assertIn(
            "- `common/static_modifiers/extra_modifiers.txt` — "
            "`state_construction_mult = -0.0001` (displays as +0%) — "
            "**2026-05-06**: multiplied by a big number", report)
        self.assertNotIn("extra_modifiers.txt:371", report)
        self.assertIn("`common/static_modifiers/extra_modifiers.txt:12`", report)  # unreviewed
        for gone in ("files_audited", "modifiers_in_registry_with_decimals",
                     "registry_hits", "2738", "7610"):
            self.assertNotIn(gone, report)
        self.assertIn("- total flags: 2", report)
        self.assertIn("- exempted: 1", report)


class ThresholdTests(unittest.TestCase):
    def _flags(self, lines: str, decimals, percent: bool, **entry) -> list[str]:
        with tempfile.TemporaryDirectory() as root:
            os.makedirs(os.path.join(root, "common", "static_modifiers"))
            with open(os.path.join(root, "common", "static_modifiers", "x.txt"), "w") as f:
                f.write("m = {\n" + lines + "}\n")
            result = audit(None, mod_path=root, engine_modifiers=[
                {"name": "t_add", "decimals": decimals, "percent": percent, **entry}])
        return [flag.value for flag in result.flags]

    def test_the_engine_cuts_toward_zero(self):
        """The engine cuts a figure toward zero at its decimals, so 0.00005 at two
        percent decimals prints +0.00% (state_literacy_growth_add, 2026-12-11) and
        0.009 at none prints +0%; one unit of the last shown place prints."""
        self.assertEqual(self._flags("\tt_add = 0.00005\n\tt_add = 0.0001\n", 2, True), ["0.00005"])
        self.assertEqual(self._flags("\tt_add = 0.009\n\tt_add = -0.01\n", 0, True), ["0.009"])
        self.assertEqual(self._flags("\tt_add = 0.5\n\tt_add = 1\n", 0, False), ["0.5"])

    def test_a_figure_cut_short(self):
        """2.5% at no decimals prints +2%, which reads as the real figure (owner,
        2026-12-11): flagged as well as a figure cut to zero."""
        self.assertEqual(self._flags("\tt_add = 0.025\n\tt_add = 0.03\n", 0, True), ["0.025"])
        self.assertEqual(self._flags("\tt_add = 0.025\n\tt_add = 0.02\n", 2, False), ["0.025"])

    def test_a_mod_type_with_no_decimals_shows_none(self):
        lines = "\tt_add = 0.5\n\tt_add = 2\n"
        self.assertEqual(self._flags(lines, None, False, origin="mod"), ["0.5"])
        self.assertEqual(self._flags(lines, None, False, origin="vanilla"), [])
        self.assertEqual(self._flags(lines, None, False, origin="mod", is_boolean=True), [])

    def test_the_report_prints_the_cut_figure(self):
        flag = VisibilityFlag(file="f.txt", line=1, modifier="t_add", value="-0.025",
                              value_float=-0.025, decimals=0, percent=True, min_visible=0.01)
        report = render_report(AuditResult(flags=[flag]))
        self.assertIn("(intended: -2.5%) → displays as -2%", report)


if __name__ == "__main__":
    unittest.main()
