""".gitignore contract: canonical content is never ignored, derived output always is.

AGENTS.md makes data/topics/**/*.jsonl, notes/** and both Skill mirrors
authoritative and non-reproducible, while _site/, _p0_audit/, browser-artifacts/,
caches and logs are derived. This suite pins that split so an ignore edit cannot
silently drop the catalog, a rendered note or a Skill mirror from version control.
"""
import shutil
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GITIGNORE = ROOT / ".gitignore"

CORE_TREES = ("notes", "data", "site", "schemas", "tools", "tests",
              ".pi", ".claude", "scripts", ".github", "videos")

# Paths that must never reach version control.
DERIVED = (
    "_site/index.html",
    "_site/downloads/PRI-X-000/en/xiaohongshu/images.zip",
    "_site-preview/index.html",
    "_p0_audit/report.json",
    "browser-artifacts/desktop.png",
    "notes/primary/g01/x/PRI-X/en/xiaohongshu/images.zip",
    "scripts/state/bundle-v2/jobs.sqlite3",
    "scripts/state/video-v1/cache/JUN-X/zh-CN/douyin/preview/deadbeef/video.mp4",
    "scripts/.venv/pyvenv.cfg",
    "tests/__pycache__/test_site.cpython-312.pyc",
    "scripts/local.json",
    "logs/run.log",
    "build.tmp",
    ".env",
    ".env.production",
    "notes/x/.DS_Store",
)

# Paths that must stay trackable even if a broad rule is added later.
CANONICAL = (
    "notes/primary/g01/x/PRI-X/zh-CN/xiaohongshu/content.json",
    "notes/primary/g01/x/PRI-X/zh-CN/xiaohongshu/note.html",
    "notes/primary/g01/x/PRI-X/zh-CN/xiaohongshu/png/card-01.png",
    "notes/primary/g01/x/PRI-X/zh-CN/xiaohongshu/png/manifest.json",
    "notes/primary/g01/x/PRI-X/zh-CN/xiaohongshu/review.md",
    "notes/primary/g01/x/PRI-X/zh-CN/xiaohongshu/publication.json",
    "notes/senior/x/.gitkeep",
    "data/topics/primary/g01.jsonl",
    "data/views/by-domain/algebra.jsonl",
    "site/library.css",
    "schemas/topic.schema.json",
    "tools/build_site.py",
    "tests/test_site.py",
    ".pi/skills/math-note-design/SKILL.md",
    ".claude/skills/math-note-design/SKILL.md",
    ".pi/skills/manim-video-production/SKILL.md",
    ".claude/skills/curriculum-prompt-suite/agents/openai.yaml",
    "videos/junior/g07/JUN-X/zh-CN/douyin/publication.json",
)


def have_git():
    return bool(shutil.which("git")) and (ROOT / ".git").exists()


def git(*args, stdin=None):
    return subprocess.run(["git", *args], cwd=ROOT, input=stdin, capture_output=True)


def git_out(*args, stdin=None):
    proc = git(*args, stdin=stdin)
    if proc.returncode != 0:
        raise AssertionError(proc.stderr.decode())
    return proc.stdout.decode()


def ignored(paths):
    """Return the subset of paths git would ignore, ignoring tracked-ness."""
    if not paths:
        return set()
    # check-ignore exits 1 when nothing matched, which is a valid empty result.
    proc = git("check-ignore", "--no-index", "-z", "--stdin",
               stdin="\0".join(paths).encode())
    if proc.returncode not in (0, 1):
        raise AssertionError(proc.stderr.decode())
    return {p for p in proc.stdout.decode().split("\0") if p}


def guard_negations():
    """Extension guards from the last block of .gitignore, e.g. {'json','png'}."""
    found = set()
    for line in GITIGNORE.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line.startswith("!*.") and len(line) > 3:
            found.add(line[3:].lower())
    return found


@unittest.skipUnless(have_git(), "requires a git checkout")
class IgnoreContract(unittest.TestCase):
    def test_no_tracked_file_is_ignored(self):
        """The invariant behind every AGENTS.md data rule: nothing tracked is hidden."""
        tracked = [p for p in git_out("ls-files", "-z").split("\0") if p]
        self.assertGreater(len(tracked), 9000)
        self.assertEqual(ignored(tracked), set(),
                         "tracked files must never match .gitignore")

    def test_core_trees_stay_tracked(self):
        for tree in CORE_TREES:
            files = [p for p in git_out("ls-files", "-z", tree).split("\0") if p]
            self.assertTrue(files, f"{tree}/ must stay under version control")
        notes = [p for p in git_out("ls-files", "-z", "notes").split("\0") if p]
        self.assertGreater(len(notes), 5000, "rendered notes must stay tracked")

    def test_canonical_paths_are_never_ignored(self):
        self.assertEqual(ignored(CANONICAL), set())

    def test_every_tracked_core_extension_is_guarded(self):
        """A new canonical asset type (say .svg) must be added to the guard block."""
        tracked = [p for p in git_out("ls-files", "-z", *CORE_TREES).split("\0") if p]
        extensions = {Path(p).suffix.lstrip(".").lower() for p in tracked} - {""}
        missing = sorted(extensions - guard_negations())
        self.assertEqual(missing, [], f"unguarded canonical extensions: {missing}")

    def test_derived_and_local_paths_stay_ignored(self):
        self.assertEqual(ignored(DERIVED), set(DERIVED))


if __name__ == "__main__":
    unittest.main()
