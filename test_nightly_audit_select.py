"""Tests for the nightly audit target selector's doc-affinity greedy selection.

Focuses on `select_targets()`: seed identity, clustering behavior, outlier
override, empty-docs handling, determinism, and budget enforcement. The
per-file base score (`score_candidate`) is patched in most tests to strip the
random jitter and pin scores to the audit state, so assertions are
deterministic.
"""

import random
import sys
import tempfile
import unittest
from datetime import date as Date
from pathlib import Path
from unittest.mock import patch

REPO_ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(REPO_ROOT / "scripts"))

import nightly_audit_select as nas
from nightly_audit_select import (
    FILE_CAP,
    INTENTIONALLY_NOT_EXCLUDED,
    LINE_BUDGET,
    NEW_DOC_PENALTY,
    RECENT_FINDINGS_CAP,
    area_and_docs,
    days_since,
    detect_registry_drift,
    resolve_output_dir,
    select_targets,
)


def _state(entries):
    return {"version": 1, "files": entries}


def _candidates(specs):
    """specs: list of (rel_path, line_count). Returns the (abs, rel, n) tuples
    select_targets expects."""
    return [(Path("/nonexistent") / rel, rel, n) for rel, n in specs]


def _no_jitter_score(rel, state, today, rng):
    """score_candidate stand-in that strips the rng jitter so base scores are
    pinned to (days_since_last_audited + findings_boost)."""
    fs = state.get("files", {}).get(rel, {})
    days = days_since(fs.get("last_audited"), today)
    findings = fs.get("recent_findings", 0) or 0
    return float(days) + min(findings, RECENT_FINDINGS_CAP) * 0.5


# --------------------------------------------------------------------------- #
# Sanity: doc mappings the tests rely on
# --------------------------------------------------------------------------- #

class DocMappingSanityTest(unittest.TestCase):
    """The clustering tests assume specific path → docs mappings. If
    `_DOC_MAPPING_RAW` changes, these assertions fail loudly so the tests can
    be updated alongside the mapping rather than silently misbehaving."""

    def test_social_tensions_event_docs(self):
        _, docs = area_and_docs("events/social_tensions_events.txt")
        self.assertIn("docs/guides/event_creation_guide.md", docs)
        self.assertIn("docs/vanilla/vanilla_politics_reference.md", docs)

    def test_movement_event_shares_docs_with_social_tensions(self):
        _, docs_a = area_and_docs("events/social_tensions_events.txt")
        _, docs_b = area_and_docs("events/movement_events.txt")
        self.assertEqual(set(docs_a), set(docs_b))

    def test_technology_introduces_new_doc(self):
        _, docs_event = area_and_docs("events/social_tensions_events.txt")
        _, docs_tech = area_and_docs("common/technology/foo.txt")
        self.assertTrue(set(docs_tech) - set(docs_event))

    def test_gfx_asset_has_empty_docs(self):
        _, docs = area_and_docs("gfx/portraits/extra.asset")
        self.assertEqual(docs, [])


# --------------------------------------------------------------------------- #
# Selection behavior
# --------------------------------------------------------------------------- #

class SelectTargetsTest(unittest.TestCase):
    def setUp(self):
        self.today = Date(2026, 5, 16)
        # Strip jitter so base scores are reproducible per (rel, state).
        patcher = patch.object(nas, "score_candidate", side_effect=_no_jitter_score)
        patcher.start()
        self.addCleanup(patcher.stop)

    # ----- seed -------------------------------------------------------------

    def test_seed_is_highest_base_score(self):
        """The first pick must be the highest base-score candidate — the
        penalty doesn't apply on the seed, so a many-doc stale file beats a
        zero-doc fresh file."""
        cands = _candidates([
            ("events/social_tensions_events.txt", 100),
            ("common/laws/00_laws.txt", 100),
        ])
        state = _state({
            "events/social_tensions_events.txt": {"last_audited": "2025-01-01"},
            "common/laws/00_laws.txt": {"last_audited": "2026-05-15"},
        })
        targets = select_targets(cands, state, self.today, random.Random(0))
        self.assertEqual(targets[0]["path"], "events/social_tensions_events.txt")

    # ----- clustering -------------------------------------------------------

    def test_post_seed_prefers_shared_docs(self):
        """After the seed picks an events file, another events file (zero new
        docs) beats an equally-stale technology file (one new doc)."""
        cands = _candidates([
            ("events/social_tensions_events.txt", 100),
            ("events/movement_events.txt", 100),
            ("common/technology/foo.txt", 100),
        ])
        state = _state({
            # Seed clearly stalest.
            "events/social_tensions_events.txt": {"last_audited": "2026-05-10"},  # 6d
            # Same staleness as tech — clustering decides the tiebreak.
            "events/movement_events.txt": {"last_audited": "2026-05-14"},          # 2d
            "common/technology/foo.txt": {"last_audited": "2026-05-14"},           # 2d
        })
        targets = select_targets(cands, state, self.today, random.Random(0))
        order = [t["path"] for t in targets]
        self.assertEqual(order[0], "events/social_tensions_events.txt")
        self.assertEqual(order[1], "events/movement_events.txt")
        self.assertEqual(order[2], "common/technology/foo.txt")

    # ----- outlier override -------------------------------------------------

    def test_stale_outlier_breaks_cluster_when_gap_exceeds_penalty(self):
        """A different-area file should still be picked over a cluster member
        when its staleness gap exceeds NEW_DOC_PENALTY * new_doc_count."""
        cands = _candidates([
            ("events/social_tensions_events.txt", 100),  # seed: 30d
            ("events/movement_events.txt", 100),          # 2d, 0 new docs → eff 2
            ("common/technology/foo.txt", 100),           # 10d, 1 new doc → eff 5
        ])
        state = _state({
            "events/social_tensions_events.txt": {"last_audited": "2026-04-16"},  # 30d
            "events/movement_events.txt": {"last_audited": "2026-05-14"},          # 2d
            "common/technology/foo.txt": {"last_audited": "2026-05-06"},           # 10d
        })
        # Sanity: penalty=5, so tech eff = 10 - 5*1 = 5 > movement eff = 2.
        self.assertGreater(10 - NEW_DOC_PENALTY * 1, 2)

        targets = select_targets(cands, state, self.today, random.Random(0))
        order = [t["path"] for t in targets]
        self.assertEqual(order[0], "events/social_tensions_events.txt")
        self.assertEqual(order[1], "common/technology/foo.txt")
        self.assertEqual(order[2], "events/movement_events.txt")

    def test_cluster_holds_when_outlier_gap_is_small(self):
        """Symmetric to the override test: a small staleness gap (< penalty)
        does NOT let the outlier break the cluster."""
        cands = _candidates([
            ("events/social_tensions_events.txt", 100),  # seed: 30d
            ("events/movement_events.txt", 100),          # 3d, 0 new docs → eff 3
            ("common/technology/foo.txt", 100),           # 6d, 1 new doc → eff 1
        ])
        state = _state({
            "events/social_tensions_events.txt": {"last_audited": "2026-04-16"},
            "events/movement_events.txt": {"last_audited": "2026-05-13"},
            "common/technology/foo.txt": {"last_audited": "2026-05-10"},
        })
        targets = select_targets(cands, state, self.today, random.Random(0))
        self.assertEqual(targets[1]["path"], "events/movement_events.txt")

    # ----- empty docs -------------------------------------------------------

    def test_empty_docs_file_incurs_no_penalty(self):
        """A file with empty docs (gfx scaffolding, generic common/ fallback)
        should compete on base score alone — the marginal-doc penalty is
        5 * 0 = 0."""
        cands = _candidates([
            ("events/social_tensions_events.txt", 100),  # seed: 5d
            ("gfx/portraits/extra.asset", 100),           # 4d, 0 docs → eff 4
            ("common/technology/foo.txt", 100),           # 4d, 1 new doc → eff -1
        ])
        state = _state({
            "events/social_tensions_events.txt": {"last_audited": "2026-05-11"},
            "gfx/portraits/extra.asset": {"last_audited": "2026-05-12"},
            "common/technology/foo.txt": {"last_audited": "2026-05-12"},
        })
        targets = select_targets(cands, state, self.today, random.Random(0))
        order = [t["path"] for t in targets]
        self.assertEqual(order[1], "gfx/portraits/extra.asset")

    # ----- determinism ------------------------------------------------------

    def test_same_inputs_produce_same_selection(self):
        """select_targets must be deterministic given identical inputs (the
        random.Random instance is its only randomness source)."""
        cands = _candidates([
            ("events/social_tensions_events.txt", 100),
            ("events/movement_events.txt", 100),
            ("common/technology/foo.txt", 100),
            ("common/laws/00_laws.txt", 100),
            ("gfx/portraits/extra.asset", 100),
        ])
        state = _state({})  # all files cold-start
        a = select_targets(cands, state, self.today, random.Random(42))
        b = select_targets(cands, state, self.today, random.Random(42))
        self.assertEqual(
            [t["path"] for t in a],
            [t["path"] for t in b],
        )

    # ----- budget / cap -----------------------------------------------------

    def test_line_budget_respected(self):
        """Total selected lines must not exceed LINE_BUDGET (except when the
        seed alone exceeds it — the huge-file fallback)."""
        # 10 files at 400 lines each = 4000, well over the 2500 budget.
        cands = _candidates([
            ("events/social_tensions_events.txt", 400),
            ("events/movement_events.txt", 400),
            ("events/economic_events.txt", 400),
            ("events/un_overview_events.txt", 400),
            ("events/space_events.txt", 400),
            ("events/nuclear_events.txt", 400),
            ("events/decolonization_events.txt", 400),
            ("events/repeatable_events.txt", 400),
            ("common/laws/00_laws.txt", 400),
            ("common/technology/foo.txt", 400),
        ])
        state = _state({})
        targets = select_targets(cands, state, self.today, random.Random(0))
        total = sum(t["lines"] for t in targets)
        # First pick is allowed to exceed alone (huge-file fallback); here no
        # single file does. All picks must fit collectively.
        self.assertLessEqual(total, LINE_BUDGET)

    def test_file_cap_respected(self):
        """No more than FILE_CAP targets, regardless of remaining budget."""
        # 20 small files — line budget would allow all of them.
        cands = _candidates([
            ("events/social_tensions_events.txt", 50),
        ] + [(f"events/movement_events_{i}.txt", 50) for i in range(25)])
        state = _state({})
        targets = select_targets(cands, state, self.today, random.Random(0))
        self.assertLessEqual(len(targets), FILE_CAP)

    def test_huge_seed_taken_even_if_over_budget(self):
        """If the highest-scoring candidate alone exceeds LINE_BUDGET, the
        seed pick is still taken (sliced) — never returning zero targets."""
        cands = _candidates([
            ("events/social_tensions_events.txt", 10_000),  # >> budget, will slice
        ])
        state = _state({})
        targets = select_targets(cands, state, self.today, random.Random(0))
        self.assertEqual(len(targets), 1)
        self.assertIsNotNone(targets[0]["line_range"])


# --------------------------------------------------------------------------- #
# Registry drift
# --------------------------------------------------------------------------- #

class RegistryDriftTest(unittest.TestCase):
    """Integration tests against the real `docs/auto_generated_files.md` and the
    in-script `EXCLUDED_GLOBS` / `INTENTIONALLY_NOT_EXCLUDED` lists. These flag
    drift the moment a hand-authored input directory enters the registry
    without a matching classification entry — the noise issue #75 surfaced."""

    def test_company_types_classified_as_intentional_input(self):
        """Registry lists `common/company_types/*.txt` as input to
        gen_company_building_cleanup.py. It must remain audit-eligible (it's
        hand-authored data, not generator output), so it belongs in
        INTENTIONALLY_NOT_EXCLUDED — not EXCLUDED_GLOBS."""
        self.assertIn("common/company_types/*.txt", INTENTIONALLY_NOT_EXCLUDED)

    def test_no_unclassified_registry_drift(self):
        """`detect_registry_drift()` must return an empty `drift_added` list:
        every registry-listed audit-relevant path is either in EXCLUDED_GLOBS
        (wholly generator-managed, skip) or INTENTIONALLY_NOT_EXCLUDED (partial
        or input-only, keep auditing). A non-empty list means a new generator
        landed without classification — fix by adding the path to whichever
        list applies."""
        drift_added, _ = detect_registry_drift()
        self.assertEqual(
            drift_added,
            [],
            msg=(
                f"Unclassified entries in docs/auto_generated_files.md: {drift_added}. "
                "Add each to EXCLUDED_GLOBS (if generator-output) or INTENTIONALLY_NOT_EXCLUDED "
                "(if generator-input/partially-managed) in scripts/nightly_audit_select.py."
            ),
        )


# --------------------------------------------------------------------------- #
# Manual re-run versioning
# --------------------------------------------------------------------------- #

class ResolveOutputDirTest(unittest.TestCase):
    """`resolve_output_dir` is what lets the /nightly-audit skill safely re-run
    same-day without clobbering the existing prompt/targets the prior run's
    PR body links to. Scheduled runs leave allow_rerun=False and keep
    overwriting (idempotent under the marker-gate)."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name)
        self.date = "2026-05-17"

    def test_no_existing_dir_returns_bare_date(self):
        path, label = resolve_output_dir(self.base, self.date, allow_rerun=True)
        self.assertEqual(path, self.base / self.date)
        self.assertEqual(label, self.date)

    def test_allow_rerun_false_always_returns_bare_date(self):
        """Scheduled-path behavior: pass through unchanged even if dir exists."""
        (self.base / self.date).mkdir()
        path, label = resolve_output_dir(self.base, self.date, allow_rerun=False)
        self.assertEqual(path, self.base / self.date)
        self.assertEqual(label, self.date)

    def test_existing_dir_returns_v2(self):
        (self.base / self.date).mkdir()
        path, label = resolve_output_dir(self.base, self.date, allow_rerun=True)
        self.assertEqual(path, self.base / f"{self.date}-v2")
        self.assertEqual(label, f"{self.date}-v2")

    def test_existing_v2_returns_v3(self):
        (self.base / self.date).mkdir()
        (self.base / f"{self.date}-v2").mkdir()
        path, label = resolve_output_dir(self.base, self.date, allow_rerun=True)
        self.assertEqual(path, self.base / f"{self.date}-v3")
        self.assertEqual(label, f"{self.date}-v3")

    def test_gaps_in_version_sequence_take_the_next_gap(self):
        """If v2 and v4 exist but not v3 (unlikely but possible if a run was
        deleted), the next pick fills the v3 gap. Keeps the sequence dense."""
        (self.base / self.date).mkdir()
        (self.base / f"{self.date}-v2").mkdir()
        (self.base / f"{self.date}-v4").mkdir()
        path, label = resolve_output_dir(self.base, self.date, allow_rerun=True)
        self.assertEqual(label, f"{self.date}-v3")


# --------------------------------------------------------------------------- #
# Auditable line count (BOM-only / empty-stub gating)
# --------------------------------------------------------------------------- #

class AuditableLineCountTest(unittest.TestCase):
    """`_auditable_line_count` gates enumerate_candidates so BOM-only /
    comment-only / blank stubs never get selected (issue #206a). It counts only
    non-blank, non-`#`-comment lines after stripping a leading UTF-8 BOM."""

    def _write(self, content: str) -> Path:
        tmp = tempfile.NamedTemporaryFile(
            mode="w", suffix=".txt", delete=False, encoding="utf-8"
        )
        tmp.write(content)
        tmp.close()
        path = Path(tmp.name)
        self.addCleanup(path.unlink)
        return path

    def test_bom_only_file_counts_zero(self):
        """A 3-byte BOM-only file (the exact shape of the deleted stubs) has no
        auditable content, so it must count as 0 and get skipped."""
        path = self._write("﻿")
        self.assertEqual(path.stat().st_size, 3)  # EF BB BF
        self.assertEqual(nas._auditable_line_count(path), 0)

    def test_bom_prefixed_content_is_counted(self):
        """A leading BOM in front of a real content line still counts the
        line — the BOM is stripped, not the content."""
        path = self._write("﻿culture = { foo = yes }\n")
        self.assertEqual(nas._auditable_line_count(path), 1)

    def test_comment_and_blank_only_counts_zero(self):
        path = self._write("# a comment\n\n   \n\t# indented comment\n")
        self.assertEqual(nas._auditable_line_count(path), 0)

    def test_real_content_counts_non_blank_non_comment(self):
        path = self._write(
            "# header comment\n"
            "law_foo = {\n"
            "\n"
            "    icon = bar   # trailing note is not a pure comment\n"
            "}\n"
        )
        # 3 auditable lines: `law_foo = {`, the `icon = bar` line, and `}`.
        self.assertEqual(nas._auditable_line_count(path), 3)

    def test_missing_file_counts_zero(self):
        """OSError (unreadable / missing) resolves to 0 so the candidate is
        skipped rather than crashing the walk."""
        self.assertEqual(
            nas._auditable_line_count(Path("/nonexistent/nope.txt")), 0
        )

    def test_bom_only_file_excluded_by_enumerate(self):
        """Integration: point enumerate_candidates at a temp repo containing a
        BOM-only stub next to a real file. Only the real file is returned — the
        BOM-only stub (the bug in #206a) is skipped. Uses a patched REPO_ROOT so
        nothing is written into the actual working tree."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "common").mkdir()
            bom_path = root / "common" / "bom_only_stub.txt"
            bom_path.write_bytes(b"\xef\xbb\xbf")  # exactly the deleted stubs
            real_path = root / "common" / "real_content.txt"
            real_path.write_text("law_x = { icon = y }\n", encoding="utf-8")

            with patch.object(nas, "REPO_ROOT", root), \
                    patch.object(nas, "SCAN_ROOTS", ["common"]):
                rels = {rel for _, rel, _ in nas.enumerate_candidates()}

            self.assertIn("common/real_content.txt", rels)
            self.assertNotIn("common/bom_only_stub.txt", rels)


class LocStyleSectionTests(unittest.TestCase):
    """The loc-style review section (docs/superpowers/specs/2026-12-01-loc-ai-tells-design.md § Layer 3)."""

    ITEMS = [
        {"id": "0123456789", "source": "corpus", "title": "phrase: the duty officer", "pattern": "the duty officer",
         "keys": ["a.1.f", "b.1.f"], "score": 120.0, "action": "review", "issue": None,
         "detail": {"category": "corpus-repetition", "member_ids": ["0123456789"]}},
        {"id": "abcdefabcd", "source": "baseline", "title": "ai-word in te_x_l_english.yml", "pattern": "ai-word",
         "keys": ["c_desc"], "score": 1.0, "action": "comment", "issue": 42,
         "detail": {"category": "baseline", "new_keys": ["c_desc"]}},
    ]

    def run_main(self, argv, queue=None):
        self.tmp = Path(tempfile.mkdtemp())
        calls = []

        def fake_queue(n):
            calls.append(n)
            return queue if queue is not None else (self.ITEMS, None)

        import io
        from contextlib import redirect_stdout
        out = io.StringIO()
        with patch.object(nas, "fetch_loc_style_queue", fake_queue), \
                patch.object(nas.nas_state, "write_cache", lambda *a, **k: None), redirect_stdout(out):
            code = nas.main([*argv, "--date", "2026-12-01"] + ([] if "--dry-run" in argv else ["--out-dir", str(self.tmp)]))
        prompt = (self.tmp / "prompt.md").read_text(encoding="utf-8") if (self.tmp / "prompt.md").exists() else ""
        return code, prompt, calls, out.getvalue()

    def test_untargeted_run_has_loc_style_section(self):
        import json
        code, prompt, calls, _ = self.run_main([])
        self.assertEqual(code, 0)
        self.assertEqual(calls, [5])
        self.assertIn("## Loc-style review", prompt)
        self.assertLess(prompt.index("## Loc-style review"), prompt.index("## Bar for filing"))
        for item in self.ITEMS:
            self.assertIn(item["id"], prompt)
        self.assertIn("<!-- loc-style:", prompt)
        self.assertIn("loc_corpus_allow.txt", prompt)
        targets = json.loads((self.tmp / "targets.json").read_text(encoding="utf-8"))
        self.assertEqual(targets["loc_style_items"], ["0123456789", "abcdefabcd"])

    def test_areas_loc_style_alone(self):
        code, _, calls, out = self.run_main(["--areas", "loc_style", "--dry-run"])
        self.assertEqual(code, 0)
        self.assertEqual(calls, [5])
        self.assertIn("selected=0", out)
        self.assertIn("0123456789", out)

    def test_areas_loc_style_alone_writes_a_prompt(self):
        code, prompt, _, _ = self.run_main(["--areas", "loc_style", "--loc-style-items", "3"])
        self.assertEqual(code, 0)
        self.assertIn("## Loc-style review", prompt)
        self.assertIn("No file targets", prompt)

    def test_steps_scope_the_reviewed_comment_and_check_the_baseline(self):
        text = "\n".join(nas.render_loc_style(self.ITEMS, None, "2026-12-01"))
        self.assertIn("(loc_style: <rule>)", text)
        self.assertIn("check_loc_style.py --check", text)
        self.assertIn("PR body", text)  # the markers of a not-real verdict, so the next run skips it until merge

    def test_a_loc_style_only_run_skips_the_state_helper(self):
        # The helper refuses a targets.json with no targets; the prompt must not send the agent there.
        _, prompt, _, _ = self.run_main(["--areas", "loc_style"])
        self.assertNotIn("nightly_audit_state_update.py", prompt)
        self.assertIn("prompt.md", prompt)
        _, prompt, _, _ = self.run_main([])
        self.assertIn("nightly_audit_state_update.py", prompt)

    def test_no_loc_style_flag(self):
        code, prompt, calls, _ = self.run_main(["--no-loc-style"])
        self.assertEqual(code, 0)
        self.assertEqual(calls, [])
        self.assertNotIn("## Loc-style review", prompt)

    def test_a_targeted_run_without_the_area_has_no_section(self):
        code, prompt, calls, _ = self.run_main(["--areas", "gui"])
        self.assertEqual(code, 0)
        self.assertEqual(calls, [])

    def test_queue_failure_does_not_abort(self):
        code, prompt, _, _ = self.run_main([], queue=(None, "No module named yaml"))
        self.assertEqual(code, 0)
        self.assertIn("loc-style queue unavailable: No module named yaml", prompt)

    def test_a_big_item_shows_its_chains_and_a_sample(self):
        keys = [f"k{i}" for i in range(300)]
        big = {"id": "1111111111", "source": "corpus", "title": "punctuation: : colon", "pattern": ": colon",
               "keys": keys, "score": 9.0, "action": "review", "issue": None,
               "detail": {"category": "corpus-shape", "chains": ["chain_a", "chain_b"], "tracked_by": "chains",
                          "texts": [{"key": k, "file": "f.yml", "line": 1, "chain": "chain_b" if k == "k299" else "chain_a"}
                                    for k in keys]}}
        text = "\n".join(nas.render_loc_style([big], None, "2026-12-01"))
        self.assertIn("`chain_a`", text)
        self.assertIn("`k0`", text)
        self.assertIn("`k299`", text)  # the sample takes each chain in turn, not the first 20 by key
        self.assertNotIn("`k298`", text)
        self.assertIn("280 more", text)
        self.assertIn("across 2 chains", text)

    def test_fetch_reports_a_failing_queue(self):
        import subprocess

        def failing(*a, **k):
            return subprocess.CompletedProcess(a, 1, stdout="", stderr="Traceback\nModuleNotFoundError: yaml\n")

        self.assertEqual(nas.fetch_loc_style_queue(5, run=failing), (None, "ModuleNotFoundError: yaml"))


if __name__ == "__main__":
    unittest.main()
