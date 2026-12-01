"""`scripts/analysis/loc_style_queue.py`: what the nightly loc-style review works through."""
import json
import subprocess
import unittest

import scripts.analysis.loc_corpus_tells as lct
import scripts.analysis.loc_style_queue as q


def item(id_, keys, source="baseline", score=1.0, category="baseline", members=None):
    detail = {"category": category}
    if members:
        detail["member_ids"] = members
    return q.QueueItem(id=id_, source=source, title=id_, pattern=id_, keys=list(keys), score=score, action="review",
                       issue=None, detail=detail)


def issue(number, state="OPEN", reason=None, keys=()):
    return q.IssueRef(number=number, state=state, state_reason=reason, keys=set(keys))


class BuildQueueTests(unittest.TestCase):
    def test_open_issue_with_all_keys_drops_item(self):
        self.assertEqual(q.build_queue([item("a" * 10, ["k1", "k2"])], {"a" * 10: issue(5, keys={"k1", "k2", "k3"})}), [])

    def test_open_issue_missing_a_key_gives_comment(self):
        out = q.build_queue([item("a" * 10, ["k1", "k2"])], {"a" * 10: issue(5, keys={"k1"})})
        self.assertEqual([(i.action, i.issue, i.detail["new_keys"]) for i in out], [("comment", 5, ["k2"])])

    def test_closed_completed_gives_reopen(self):
        out = q.build_queue([item("a" * 10, ["k1"])], {"a" * 10: issue(5, "CLOSED", "COMPLETED", {"k1"})})
        self.assertEqual([(i.action, i.issue) for i in out], [("reopen", 5)])

    def test_closed_not_planned_gives_record_not_real(self):
        out = q.build_queue([item("a" * 10, ["k1"])], {"a" * 10: issue(5, "CLOSED", "NOT_PLANNED", {"k1"})})
        self.assertEqual([(i.action, i.issue) for i in out], [("record-not-real", 5)])

    def test_a_member_id_matches_an_issue(self):
        # A corpus group whose top pattern changed is still the issue filed under an earlier member's id.
        out = q.build_queue([item("b" * 10, ["k1"], members=["a" * 10, "b" * 10])], {"a" * 10: issue(7, keys={"k1"})})
        self.assertEqual(out, [])

    def test_an_item_too_big_to_list_is_tracked_by_chain(self):
        # 1,477 texts cannot go in an issue body (GitHub stops at 65,536 characters): the issue lists the chains.
        big = item("a" * 10, [f"k{i}" for i in range(q.KEY_LIST_CAP + 1)], "corpus", category="corpus-shape")
        big.detail["chains"] = ["c1", "c2"]
        self.assertEqual(q.build_queue([big], {"a" * 10: issue(5, keys={"c1", "c2", "k1"})}), [])
        out = q.build_queue([big], {"a" * 10: issue(5, keys={"c1"})})
        self.assertEqual([(i.action, i.detail["new_keys"], i.detail["tracked_by"]) for i in out],
                         [("comment", ["c2"], "chains")])

    def test_a_listable_item_is_tracked_by_key(self):
        out = q.build_queue([item("a" * 10, ["k1"])], {})
        self.assertEqual(out[0].detail["tracked_by"], "keys")

    def test_no_issue_gives_review(self):
        self.assertEqual([i.action for i in q.build_queue([item("a" * 10, ["k1"])], {})], ["review"])

    def test_categories_take_turns(self):
        # Scores are not comparable across sources: the approved register's phrases must not fill every night.
        items = [item(f"r{i:09d}", [f"k{i}"], "corpus", 400 - i, "corpus-repetition") for i in range(4)]
        items += [item(f"s{i:09d}", [f"s{i}"], "corpus", 10 - i, "corpus-shape") for i in range(2)]
        items += [item(f"b{i:09d}", [f"b{i}"], "baseline", 3 - i, "baseline") for i in range(2)]
        order = [i.detail["category"] for i in q.build_queue(items, {})]
        self.assertEqual(order[:3], ["corpus-repetition", "corpus-shape", "baseline"])
        self.assertEqual(sorted(order), sorted(i.detail["category"] for i in items))


class OfflineTests(unittest.TestCase):
    def test_gh_failure_is_offline(self):
        def missing(*a, **k):
            raise FileNotFoundError("gh")

        def failing(*a, **k):
            return subprocess.CompletedProcess(a, 1, stdout="", stderr="not logged in")

        self.assertIsNone(q.fetch_issues(run=missing))
        self.assertIsNone(q.fetch_issues(run=failing))
        out = q.build_queue([item("a" * 10, ["k1"])], None)
        self.assertEqual([(i.action, i.detail.get("issues_unknown")) for i in out], [("review", True)])

    def test_fetch_reads_markers_and_keys(self):
        payload = [{"number": 9, "state": "OPEN", "stateReason": "", "body": "x `k1` <!-- loc-style:0123456789 -->",
                    "comments": [{"body": "also `k2`"}]}]

        def ok(*a, **k):
            return subprocess.CompletedProcess(a, 0, stdout=json.dumps(payload), stderr="")

        found = q.fetch_issues(run=ok)
        self.assertEqual(found["0123456789"].number, 9)
        self.assertEqual(found["0123456789"].keys, {"k1", "k2"})

    def gh_returning(self, payload):
        def ok(*a, **k):
            return subprocess.CompletedProcess(a, 0, stdout=json.dumps(payload), stderr="")
        return ok

    def test_a_duplicate_issue_is_ignored(self):
        # Closing one of two copies as a duplicate must not bring the item back as `reopen`.
        m = "<!-- loc-style:0123456789 -->"
        found = q.fetch_issues(run=self.gh_returning([
            {"number": 12, "state": "CLOSED", "stateReason": "DUPLICATE", "body": m, "comments": []},
            {"number": 11, "state": "OPEN", "stateReason": None, "body": m + " `k1`", "comments": []}]))
        self.assertEqual(found["0123456789"].number, 11)
        self.assertEqual(q.fetch_issues(run=self.gh_returning(
            [{"number": 12, "state": "CLOSED", "stateReason": "DUPLICATE", "body": m, "comments": []}])), {})

    def test_an_open_issue_wins_over_a_closed_one(self):
        m = "<!-- loc-style:0123456789 -->"
        for order in (1, -1):  # gh lists newest first; the answer must not depend on the order
            found = q.fetch_issues(run=self.gh_returning([
                {"number": 20, "state": "OPEN", "stateReason": None, "body": m, "comments": []},
                {"number": 5, "state": "CLOSED", "stateReason": "COMPLETED", "body": m, "comments": []}][::order]))
            self.assertEqual(found["0123456789"].number, 20)

    def test_a_verdict_in_an_open_pr_is_pending(self):
        # A "not real" verdict lives in the run's PR until it merges: the next run must not judge it again.
        pending = q.fetch_pending(run=self.gh_returning([
            {"number": 300, "body": "Not real: <!-- loc-style:0123456789 --> <!-- loc-style:abcdefabcd -->"},
            {"number": 301, "body": "unrelated"}]))
        self.assertEqual(pending, {"0123456789": 300, "abcdefabcd": 300})
        self.assertEqual(q.fetch_pending(run=lambda *a, **k: (_ for _ in ()).throw(FileNotFoundError("gh"))), {})
        items = [item("0123456789", ["k1"]), item("1111111111", ["k2"], members=["2222222222", "abcdefabcd"]),
                 item("3333333333", ["k3"])]
        self.assertEqual([i.id for i in q.build_queue(items, {}, pending)], ["3333333333"])

    def test_marker_parsing(self):
        self.assertEqual(q.MARKER_RE.findall("body <!-- loc-style:0123456789 --> end"), ["0123456789"])


class ItemTests(unittest.TestCase):
    def test_baseline_grouping(self):
        items = q.baseline_items()
        # 391 baseline lines on 2026-12-01 (309 native, 82 vendored gates) made 74 rule-and-file groups.
        self.assertTrue(40 <= len(items) <= 100, len(items))
        self.assertTrue(all(i.source == "baseline" and i.keys for i in items))
        self.assertEqual(len({i.id for i in items}), len(items))
        first = items[0].detail["texts"][0]
        self.assertEqual(set(first), {"key", "file", "line", "matched", "text"})

    def test_allowlisted_corpus_findings_left_out_and_same_keys_merged(self):
        def finding(pattern, keys, score, detector="phrase"):
            return lct.Finding(id=lct.finding_id(detector, pattern), detector=detector, pattern=pattern,
                               kinds=["event_flavor"], chains=["c"], keys=keys, mod_rate=0, vanilla_rate=0, ratio=0,
                               score=score)
        a = finding("the duty officer", ["x.1.f", "y.1.f"], 20)
        b = finding("the duty officer", ["x.1.f", "y.1.f"], 10, detector="opening")
        c = finding("held its breath", ["z.1.f"], 5)
        c.allowlisted = True
        out = q.corpus_items([a, b, c])
        self.assertEqual([(i.id, i.detail["category"]) for i in out], [(a.id, "corpus-repetition")])
        self.assertEqual(out[0].detail["also"], ["opening: the duty officer"])

    def test_corpus_item_lists_each_member_for_the_allowlist(self):
        # The review writes one allowlist line per member, so the item must name each one's detector and pattern.
        f = lct.Finding(id=lct.finding_id("punctuation", ": colon"), detector="punctuation", pattern=": colon",
                        kinds=["event_flavor"], chains=["a", "b"], keys=["x.1.f"], mod_rate=0, vanilla_rate=0,
                        ratio=0, score=1, variants=[": colon in a"])
        members = q.corpus_items([f])[0].detail["members"]
        self.assertEqual(members, sorted([
            {"id": lct.finding_id("punctuation", ": colon"), "detector": "punctuation", "pattern": ": colon"},
            {"id": lct.finding_id("punctuation", ": colon in a"), "detector": "punctuation", "pattern": ": colon in a"},
        ], key=lambda m: m["id"]))
        self.assertEqual(q.corpus_items([f])[0].detail["member_ids"], [m["id"] for m in members])

    def test_committed_allowlist_is_well_formed(self):
        # A malformed line is silently inert: its item would come back every night.
        for line in lct.ALLOWLIST.read_text(encoding="utf-8").splitlines():
            if line.strip() and not line.startswith("#"):
                parts = line.split("\t")
                self.assertEqual(len(parts), 5, line)
                self.assertRegex(parts[0], r"^[0-9a-f]{10}$", line)
                self.assertRegex(parts[3], r"^\d{4}-\d{2}-\d{2}$", line)

    def test_allowlist_tolerates_stray_whitespace(self):
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "allow.txt"
            path.write_text("  0123456789\tphrase\tthe duty officer\t2026-12-01\twhy \n", encoding="utf-8")
            self.assertEqual(list(lct.read_allowlist(path)), ["0123456789"])

    def test_items_locate_their_texts(self):
        # An issue lists every key with file:line; a title counts chains.
        import scripts.analysis.loc_corpus as lc
        t = lc.Text("x.1.f", "v", "v", "event_flavor", "x", "te_x_l_english.yml", 12, "")
        f = lct.Finding(id="0" * 10, detector="phrase", pattern="p q r", kinds=["event_flavor"], chains=["x"],
                        keys=["x.1.f"], mod_rate=0, vanilla_rate=0, ratio=0, score=1)
        self.assertEqual(q.corpus_items([f], texts={"x.1.f": t})[0].detail["texts"],
                         [{"key": "x.1.f", "file": "te_x_l_english.yml", "line": 12, "chain": "x"}])
        lint = q.report_items(hits=[("vale:A.B", "x.1.f", "m", "te_x_l_english.yml", 12)], texts={"x.1.f": t})
        self.assertEqual(lint[0].detail["chains"], ["x"])


if __name__ == "__main__":
    unittest.main()
