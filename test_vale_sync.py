"""`scripts/analysis/vale_sync.py`: vendoring Vale packages."""
import json
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

import scripts.analysis.vale_sync as vs


def git(cwd, *args):
    return subprocess.run(["git", "-c", "user.email=t@example.com", "-c", "user.name=t", *args],
                          cwd=cwd, check=True, capture_output=True, text=True).stdout.strip()


def make_upstream(root: Path, files: dict) -> str:
    """A git repo at root holding `files` ({relative path: text}); returns HEAD."""
    root.mkdir(parents=True, exist_ok=True)
    if not (root / ".git").exists():
        git(root, "init", "-q")
    for rel, text in files.items():
        path = root / rel
        if text is None:
            path.unlink()
            continue
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "upstream")
    return git(root, "rev-parse", "HEAD")


AITELLS = {"name": "AiTells", "repo": "example/vale-ai-tells", "style_dir": "AiTells",
           "fixtures": ["tests/fixtures.jsonl", "examples"], "license": "MIT"}


class FetchTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp)
        self.upstream = self.tmp / "upstream"
        self.head = make_upstream(self.upstream, {
            "AiTells/Dash.yml": "extends: existence\ntokens: ['—']\n",
            "AiTells/Cliche.yml": "extends: existence\ntokens: [delve]\n",
            "AiTells/README.md": "not a rule\n",
            "tests/fixtures.jsonl": '{"id": "x", "text": "a — b", "must_flag": "AiTells.Dash"}\n',
            "examples/ai-prose.md": "We delve.\n",
            "LICENSE": "MIT License\n",
        })
        self.dest = self.tmp / "vale_styles"

    def test_fetch_from_local_repo(self):
        source = vs.fetch_package(AITELLS, self.dest, source=str(self.upstream))
        pkg = self.dest / "AiTells"
        self.assertTrue((pkg / "rules" / "Dash.yml").exists())
        self.assertTrue((pkg / "rules" / "Cliche.yml").exists())
        self.assertFalse((pkg / "rules" / "README.md").exists())
        self.assertTrue((pkg / "fixtures" / "fixtures.jsonl").exists())
        self.assertTrue((pkg / "fixtures" / "ai-prose.md").exists())  # a directory's contents
        self.assertTrue((pkg / "LICENSE").exists())
        self.assertEqual(source["commit"], self.head)
        self.assertEqual(sorted(source["files"]), ["Cliche.yml", "Dash.yml"])
        on_disk = json.loads((pkg / "SOURCE.json").read_text(encoding="utf-8"))
        self.assertEqual(on_disk, source)

    def test_blob_sha_matches_git(self):
        source = vs.fetch_package(AITELLS, self.dest, source=str(self.upstream))
        self.assertEqual(source["files"]["Dash.yml"], git(self.upstream, "rev-parse", "HEAD:AiTells/Dash.yml"))

    def test_refetch_drops_a_removed_rule(self):
        vs.fetch_package(AITELLS, self.dest, source=str(self.upstream))
        make_upstream(self.upstream, {"AiTells/Cliche.yml": None})
        vs.fetch_package(AITELLS, self.dest, source=str(self.upstream))
        self.assertFalse((self.dest / "AiTells" / "rules" / "Cliche.yml").exists())


class ManifestTests(unittest.TestCase):
    def test_committed_manifest_names_both_packages(self):
        manifest = vs.read_manifest()
        self.assertEqual([p["name"] for p in manifest["packages"]], ["AiTells", "signs-of-ai-writing"])
        for pkg in manifest["packages"]:
            folder = vs.STYLES_DIR / pkg["name"]
            self.assertTrue((folder / "LICENSE").exists(), pkg["name"])
            self.assertTrue((folder / "SOURCE.json").exists(), pkg["name"])
            self.assertTrue(list((folder / "rules").glob("*.yml")), pkg["name"])


class UpdateTests(unittest.TestCase):
    """`update`: what changed upstream since the vendored copy, and (with write) taking it in."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp)
        self.upstream = self.tmp / "upstream"
        self.head = make_upstream(self.upstream, {
            "AiTells/Dash.yml": "extends: existence\ntokens: ['—']\n",
            "AiTells/Cliche.yml": "extends: existence\ntokens: [delve]\n",
            "AiTells/Old.yml": "extends: existence\ntokens: [tapestry]\n",
            "tests/fixtures.jsonl": "{}\n",
            "LICENSE": "MIT License\n",
        })
        self.dest = self.tmp / "vale_styles"
        self.record = vs.fetch_package(AITELLS, self.dest, source=str(self.upstream))
        self.table_path = self.tmp / "rules.json"

        def entry(name, **extra):
            return {"state": "gate", "kinds": ["event_flavor"], "upstream_blob": self.record["files"][name],
                    "why": "x", "decided": "2026-12-01", **extra}
        self.table = {"thresholds": {"gate_vanilla_per_1000": 5, "report_min_ratio": 2.0}, "rules": {
            "AiTells.Dash": entry("Dash.yml", exceptions=["— [A-Z]"]),
            "AiTells.Cliche": entry("Cliche.yml"), "AiTells.Old": entry("Old.yml")}}
        vs.write_table(self.table, self.table_path)
        self.manifest = {"packages": [AITELLS]}

    def run_update(self, write=False):
        return vs.update(self.manifest, sources={"AiTells": str(self.upstream)}, write=write, dest_root=self.dest,
                         table_path=self.table_path)["AiTells"]

    def snapshot(self):
        files = {str(p.relative_to(self.tmp)): p.read_bytes() for p in self.tmp.rglob("*")
                 if p.is_file() and "upstream" not in p.parts}
        return files

    def test_update_detects_added_changed_removed(self):
        head2 = make_upstream(self.upstream, {"AiTells/Cliche.yml": "extends: existence\ntokens: [delve, tapestry]\n",
                                              "AiTells/New.yml": "extends: existence\ntokens: [myriad]\n",
                                              "AiTells/Old.yml": None})
        before = self.snapshot()
        report = self.run_update()
        self.assertEqual((report["added"], report["changed"], report["removed"]),
                         (["AiTells.New"], ["AiTells.Cliche"], ["AiTells.Old"]))
        self.assertEqual((report["commit_from"], report["commit_to"]), (self.head, head2))
        self.assertEqual(self.snapshot(), before)  # without write, nothing on disk moves

    def test_update_flags_overridden_rule(self):
        make_upstream(self.upstream, {"AiTells/Dash.yml": "extends: existence\ntokens: ['—', '–']\n",
                                      "AiTells/Cliche.yml": "extends: existence\ntokens: [delve, tapestry]\n"})
        report = self.run_update(write=True)
        self.assertEqual(report["overridden_changed"], ["AiTells.Dash"])
        table = json.loads(self.table_path.read_text(encoding="utf-8"))
        source = json.loads((self.dest / "AiTells" / "SOURCE.json").read_text(encoding="utf-8"))
        # The exceptions were written for the old Dash: its blob stays the old one until someone rechecks them.
        self.assertEqual(table["rules"]["AiTells.Dash"]["upstream_blob"], self.record["files"]["Dash.yml"])
        self.assertEqual(table["rules"]["AiTells.Cliche"]["upstream_blob"], source["files"]["Cliche.yml"])

    def test_new_rule_enters_as_report(self):
        make_upstream(self.upstream, {"AiTells/New.yml": "extends: existence\ntokens: [myriad]\n",
                                      "AiTells/Old.yml": None})
        self.run_update(write=True)
        table = json.loads(self.table_path.read_text(encoding="utf-8"))
        new = table["rules"]["AiTells.New"]
        self.assertEqual(new["state"], "report")
        self.assertEqual(new["kinds"], sorted(vs.loc_corpus.PROSE_KINDS))
        self.assertTrue(new["why"])
        self.assertNotIn("AiTells.Old", table["rules"])
        rules = self.dest / "AiTells" / "rules"
        self.assertTrue((rules / "New.yml").exists())
        self.assertFalse((rules / "Old.yml").exists())

    def test_no_change_writes_nothing(self):
        before = self.snapshot()
        report = self.run_update(write=True)
        self.assertEqual(self.snapshot(), before)
        self.assertEqual((report["added"], report["changed"], report["removed"], report["other_changed"]),
                         ([], [], [], []))

    def test_a_failed_clone_writes_nothing(self):
        # Every package is staged before any is written: a second clone failing must not leave the first
        # package vendored without its table rows.
        make_upstream(self.upstream, {"AiTells/New.yml": "extends: existence\ntokens: [myriad]\n"})
        broken = {"name": "signs-of-ai-writing", "repo": "x/y", "style_dir": "s", "fixtures": [], "license": "MIT"}
        before = self.snapshot()
        with self.assertRaises(subprocess.CalledProcessError):
            vs.update({"packages": [AITELLS, broken]}, write=True, dest_root=self.dest, table_path=self.table_path,
                      sources={"AiTells": str(self.upstream), "signs-of-ai-writing": str(self.tmp / "nowhere")})
        self.assertEqual(self.snapshot(), before)

    def test_a_missing_style_dir_stops(self):
        # A renamed upstream folder would otherwise read as every rule removed, and --write would delete them.
        git(self.upstream, "mv", "AiTells", "styles")
        git(self.upstream, "commit", "-q", "-m", "rename")
        before = self.snapshot()
        with self.assertRaises(ValueError):
            self.run_update(write=True)
        self.assertEqual(self.snapshot(), before)

    def test_an_unsupported_rule_enters_off(self):
        # Upstream may use regex syntax Python can't compile; the rule enters the table switched off.
        make_upstream(self.upstream, {"AiTells/Bad.yml": "extends: existence\nraw: ['\\p{L}+ly']\n"})
        report = self.run_update(write=True)
        self.assertEqual(report["unsupported"], ["AiTells.Bad"])
        table = json.loads(self.table_path.read_text(encoding="utf-8"))
        self.assertEqual(table["rules"]["AiTells.Bad"]["state"], "off")

    def test_a_fixture_change_is_reported(self):
        make_upstream(self.upstream, {"tests/fixtures.jsonl": '{"id": "y"}\n'})
        self.assertEqual(self.run_update()["other_changed"], ["fixtures/fixtures.jsonl"])


class FakeResponse:
    def __init__(self, payload):
        self.payload = payload

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def read(self):
        return json.dumps(self.payload).encode("utf-8")


class WikipediaTests(unittest.TestCase):
    def test_wikipedia_revisions_parses(self):
        seen = []

        def get(req, timeout=None):
            seen.append(req)
            return FakeResponse({"query": {"pages": [{"title": "Wikipedia:Signs of AI writing", "revisions": [
                {"revid": 3, "parentid": 2, "timestamp": "2026-12-20T10:00:00Z", "comment": "add a tell"},
                {"revid": 2, "parentid": 1, "timestamp": "2026-12-05T10:00:00Z", "comment": "copyedit"}]}]}})

        revs = vs.wikipedia_revisions("2026-12-01", get=get)
        self.assertEqual([r["revid"] for r in revs], [2, 3])  # oldest first
        self.assertEqual(set(revs[0]), {"revid", "parentid", "timestamp", "comment"})
        url = seen[0].full_url
        self.assertIn("rvend=2026-12-01T00%3A00%3A00Z", url)
        self.assertIn("Signs_of_AI_writing", url)
        agent = seen[0].get_header("User-agent")
        # Wikimedia's User-Agent policy asks for contact information; the owner approved the public repo's URL
        # (2026-12-01), and never an email address.
        self.assertIn("(https://github.com/jakeOmega/Vic3TimelineExtended)", agent)
        self.assertNotIn("@", agent)

    def test_wikipedia_diff_as_text(self):
        body = ('<tr><td colspan="2" class="diff-lineno">Line 5:</td><td colspan="2" class="diff-lineno">Line 5:'
                '</td></tr><tr><td class="diff-marker" data-marker="−"></td><td class="diff-deletedline">'
                '<div>Words like <del class="diffchange">delve</del> &amp; tapestry</div></td>'
                '<td class="diff-marker" data-marker="+"></td><td class="diff-addedline"><div>Words like '
                '<ins class="diffchange">delve, intricate</ins> &amp; tapestry</div></td></tr>')

        def get(req, timeout=None):
            return FakeResponse({"compare": {"fromrevid": 1, "torevid": 3, "body": body}})

        self.assertEqual(vs.wikipedia_diff(1, 3, get=get).splitlines(),
                         ["@@ Line 5: @@", "- Words like delve & tapestry", "+ Words like delve, intricate & tapestry"])

    def test_an_api_error_is_not_read_as_no_revisions(self):
        # Read as "no revisions", an error would make every later monthly run stay silent.
        def error(req, timeout=None):
            return FakeResponse({"error": {"code": "badtimestamp", "info": "Invalid value"}})

        def missing(req, timeout=None):
            return FakeResponse({"query": {"pages": [{"title": "Wikipedia:Signs of AI writing", "missing": True}]}})

        for get in (error, missing):
            with self.assertRaises(vs.WikipediaError):
                vs.wikipedia_revisions("2026-12-01", get=get)
        with self.assertRaises(vs.WikipediaError):
            vs.wikipedia_diff(1, 2, get=error)
        self.assertTrue(issubclass(vs.WikipediaError, OSError))  # the CLI reports it and exits 1

    def test_a_rate_limit_is_waited_out(self):
        # Wikipedia answers 429 to cloud requests it rate-limits; the sync waits as told and asks again.
        import urllib.error
        calls, waits = [], []

        def get(req, timeout=None):
            calls.append(req)
            if len(calls) == 1:
                raise urllib.error.HTTPError(req.full_url, 429, "Too Many Requests", {"Retry-After": "7"}, None)
            return FakeResponse({"query": {"pages": [{"title": "x", "revisions": []}]}})

        self.assertEqual(vs.wikipedia_revisions("2026-12-01", get=get, sleep=waits.append), [])
        self.assertEqual(waits, [7])

        def always(req, timeout=None):
            raise urllib.error.HTTPError(req.full_url, 429, "Too Many Requests", {}, None)

        waits.clear()
        with self.assertRaises(OSError):
            vs.wikipedia_revisions("2026-12-01", get=always, sleep=waits.append)
        self.assertEqual(len(waits), vs.WIKI_ATTEMPTS - 1)
        self.assertTrue(all(w <= vs.WIKI_MAX_WAIT for w in waits))

    def test_mark_checked_rejects_a_bad_date(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp)
        path = tmp / "packages.json"
        shutil.copy(vs.MANIFEST, path)
        for day, rev in (("01/01/2027", 5), ("2027-01-01T09:00", 5), ("2027-01-01", 0)):
            with self.assertRaises(ValueError):
                vs.mark_checked(day, rev, path)
        self.assertEqual(path.read_text(encoding="utf-8"), vs.MANIFEST.read_text(encoding="utf-8"))

    def test_mark_checked_keeps_the_rest(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp)
        path = tmp / "packages.json"
        shutil.copy(vs.MANIFEST, path)
        before = path.read_text(encoding="utf-8")
        vs.mark_checked("2027-01-01", 1400000000, path)
        after = path.read_text(encoding="utf-8")
        self.assertEqual(json.loads(after)["wikipedia_checked"], {"date": "2027-01-01", "revision": 1400000000})
        self.assertEqual(json.loads(after)["packages"], json.loads(before)["packages"])
        self.assertEqual(len(after.splitlines()), len(before.splitlines()))  # the rest keeps its layout


if __name__ == "__main__":
    unittest.main()
