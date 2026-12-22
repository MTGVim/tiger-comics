import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "skills/tiger-comics/examples"


def run(*args, cwd=None, path=None):
    env = {**os.environ, "PYTHONPATH": str(ROOT / "src")}
    if path is not None:
        env["PATH"] = path
    done = subprocess.run(
        [sys.executable, "-B", "-m", "tiger_comics.cli", *map(str, args), "--json"],
        cwd=cwd,
        env=env,
        capture_output=True,
        text=True,
    )
    return done.returncode, json.loads(done.stdout)


class Cli(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.dir = Path(folder.name).resolve()

    def page(self, code):
        path = self.dir / "page.py"
        path.write_text(code, encoding="utf-8")
        return path

    @unittest.skipUnless(shutil.which("rsvg-convert"), "rsvg-convert 필요")
    def test_render_reports_saved_files_and_warnings(self):
        page = self.page(
            "from comic import *\nprint('대본 출력')\n"
            "save('a', '제목', [panel('cream', say('안녕!', 300, 64, size=22))])\n"
        )
        code, result = run("render", page, "-o", self.dir / "새 폴더")
        self.assertEqual(code, 0)
        self.assertTrue(result["warnings"])
        for path in result["files"][0].values():
            self.assertEqual(Path(path).parent, self.dir / "새 폴더")
            self.assertTrue(Path(path).stat().st_size)

    def test_missing_converter_is_an_environment_error(self):
        page = self.page("from comic import *\nsave('a', '제목', [panel('cream')])\n")
        for args in (("doctor",), ("render", page, "-o", self.dir)):
            code, result = run(*args, path=str(self.dir))
            self.assertEqual((code, result["ok"]), (3, False))
            self.assertIn("librsvg", result["error"]["hint"])

    def test_script_errors_name_the_line(self):
        code, result = run("render", self.page("x = 1\nraise ValueError('넘침')\n"))
        self.assertEqual(code, 4)
        self.assertIn("넘침 (page.py:2)", result["error"]["message"])
        code, result = run("render", self.page("from gallery import gallery\n"))
        self.assertEqual(code, 4)
        self.assertIn("comic.save", result["error"]["hint"])

    def test_engine_wins_over_same_name_next_to_the_script(self):
        (self.dir / "direction.py").write_text("raise SystemExit(9)\n")
        (self.dir / "mine.py").write_text("ok = True\n")
        code, _ = run("render", self.page("from direction import close\nfrom mine import ok\n"))
        self.assertEqual(code, 0)

    def test_check_reads_examples_without_running(self):
        for path in sorted(EXAMPLES.glob("*.py")):
            code, result = run("check", path)
            self.assertEqual(code, 0, (path.name, result))
        code, _ = run("check", self.page("from comic import say\nsay('가', 1, 1, size=9)\n"))
        self.assertEqual(code, 2)

    def test_character_keeps_existing_files(self):
        target = self.dir / "tom.svg"
        self.assertEqual(run("character", "tom", "--wear", "hood", "-o", target)[0], 0)
        before = target.read_bytes()
        self.assertEqual(run("character", "bomi", "-o", target)[0], 2)
        self.assertEqual(target.read_bytes(), before)
        self.assertEqual(run("character", "tom", "-o", self.dir / "tom.png")[0], 2)
        self.assertIn("tobi", run("character", "--list")[1]["name"])

    def test_studio_is_one_file_and_keeps_existing_files(self):
        target = self.dir / "studio.html"
        self.assertEqual(run("studio", "-o", target)[0], 0)
        before = target.read_text(encoding="utf-8")
        self.assertIn('id="sample"', before)
        self.assertNotRegex(before, r'<(?:script|link|img)[^>]+(?:src|href)="https?:')
        self.assertEqual(run("studio", "-o", target)[0], 2)
        self.assertEqual(target.read_text(encoding="utf-8"), before)
        self.assertEqual(run("studio", "-o", self.dir / "studio.txt")[0], 2)

    @unittest.skipUnless(shutil.which("rsvg-convert"), "rsvg-convert 필요")
    def test_lesson_html_is_reported(self):
        code, result = run("render", EXAMPLES / "quicksort.py", "-o", self.dir)
        self.assertEqual(code, 0)
        self.assertIn({"html": str(self.dir / "quicksort.html")}, result["files"])


if __name__ == "__main__":
    unittest.main()
