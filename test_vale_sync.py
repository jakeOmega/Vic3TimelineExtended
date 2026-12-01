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


if __name__ == "__main__":
    unittest.main()
