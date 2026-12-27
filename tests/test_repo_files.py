"""Tests for the .gitignore and tracked-files warnings in scripts/validate_board.py.
Run: python3 -m unittest discover tests"""

import contextlib
import importlib.util
import io
import os
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

SPEC = importlib.util.spec_from_file_location(
    "validate_board", Path(__file__).resolve().parent.parent / "scripts" / "validate_board.py"
)
assert SPEC is not None and SPEC.loader is not None
vb = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(vb)

TEMPLATE = vb.GITIGNORE_TEMPLATE.read_text()

# What boards track on purpose.
CLEAN = (
    "README.md",
    "slice.yaml",
    "docs/case/tray.stl",
    "docs/assets/boards/.gitkeep",
    "docs/assets/images/board_top.png",
    "docs/assets/datasheets/MCP2515.pdf",
    "docs/bench/assets/2026-10-24/raw-session.txt",
    "documentation/BOM.ods",
    "firmware/platformio.ini",
    "firmware/.vscode/extensions.json",
    "firmware/src/main.cpp",
    "firmware/test/host/Makefile",
    "hardware/BREAD_Slice.kicad_dru",
    "hardware/BREAD_Slice.kicad_pcb",
    "hardware/BREAD_Slice.kicad_pro",
    "hardware/BREAD_Slice.kicad_sch",
    "hardware/Makefile",
    "hardware/config.kibot.yaml",
    "hardware/sim/check.py",
    "hardware/sim/models/tl072.lib",
    "hardware/sim/orp_frontend.wbk",
)


class RepoFiles(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.repo = Path(self.tmp.name) / "Slice_TEST"
        self.repo.mkdir()
        self.git("init", "-q")

    def git(self, *args: str) -> None:
        subprocess.run(["git", "-C", str(self.repo), *args], check=True, capture_output=True)

    def track(self, *files: str, gitignore: str = TEMPLATE) -> list[tuple[str, str]]:
        (self.repo / ".gitignore").write_text(gitignore)
        for f in files:
            p = self.repo / f
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text("x\n")
        self.git("add", "-f", ".gitignore", *files)
        found, note = vb.repo_file_findings(self.repo)
        self.assertIsNone(note)
        return found

    def test_clean_board_is_quiet(self):
        self.assertEqual(self.track(*CLEAN), [])

    def test_each_kind_of_junk(self):
        for f in (
            "hardware/BREAD_Slice-backups/BREAD_Slice-2025-04-13_230728.zip",
            "hardware/BREAD_Slice.kicad_sch-bak",
            "hardware/BREAD_Slice.kicad_pro-bak",
            "hardware/BREAD_Slice.kicad_prl",
            "hardware/_autosave-BREAD_Slice.kicad_pcb",
            "hardware/~BREAD_Slice.kicad_pro.lck",
            "hardware/BREAD_Slice-cache.lib",
            "hardware/fp-info-cache",
            "hardware/outputs/BREAD_Slice-F_Cu.gbr",
            "hardware/outputs/BREAD_Slice-PTH.drl",
            "hardware/outputs.zip",
            "hardware/Generated/PCB.pdf",
            "hardware/sim/build/run.cir",
            "hardware/sim/__pycache__/check.cpython-312.pyc",
            "firmware/.pio/build/nano/firmware.hex",
            "firmware/test/host/build/test_firmware",
            "docs/.DS_Store",
        ):
            with self.subTest(f=f):
                found = self.track(f)
                self.assertEqual(found, [("tracked", f)])
                self.git("rm", "-q", "--cached", f)

    def test_files_of_one_folder_are_one_finding(self):
        found = self.track(*(f"hardware/BREAD_Slice-backups/{i}.zip" for i in range(12)))
        self.assertEqual(len(found), 1)
        self.assertIn(
            "12 files in hardware/BREAD_Slice-backups/, such as hardware/BREAD_Slice-backups/0.zip", found[0][1]
        )

    def test_only_tracked_files_count(self):
        (self.repo / "hardware").mkdir()
        (self.repo / "hardware" / "BREAD_Slice.kicad_prl").write_text("x\n")
        self.assertEqual(self.track("README.md"), [])

    def test_the_template_counts_before_the_repo_has_its_lines(self):
        found = self.track("hardware/fp-info-cache", gitignore=".history/\n*.kicad_prl\n")
        self.assertEqual([item for item, _ in found], [".gitignore", "tracked"])

    def test_archive_is_left_alone(self):
        self.assertEqual(self.track("archive/hw_archive/g1/BREAD_Slice.kicad_prl", "archive/fw/build/a.json"), [])

    def test_the_repo_takes_a_file_back_in(self):
        own = TEMPLATE + "\n# ── This repo ──\n# The maker's drill file, as delivered.\n!docs/maker.drl\n"
        self.assertEqual(self.track("docs/maker.drl", gitignore=own), [])
        self.assertEqual(len(self.track("docs/other.drl", gitignore=own)), 1)

    def test_a_file_that_the_repo_itself_ignores(self):
        own = TEMPLATE + "\nhardware/sim/models/AMC1311.lib\n"
        self.assertEqual(len(self.track("hardware/sim/models/AMC1311.lib", gitignore=own)), 1)

    def test_a_name_that_is_not_utf8(self):
        name = os.fsdecode(b"hardware/Gr\xfc\xdfe.bak")
        found = self.track(name)
        self.assertEqual(found, [("tracked", "hardware/Gr\ufffd\ufffde.bak")])

    def test_missing_lines_are_named(self):
        old = "\n".join(line for line in TEMPLATE.splitlines() if line not in ("*.lck", ".pio/"))
        self.assertEqual(
            self.track("README.md", gitignore=old),
            [(".gitignore", "lacks 2 line(s) of templates/gitignore: *.lck .pio/")],
        )

    def test_not_a_git_checkout(self):
        with tempfile.TemporaryDirectory() as d, mock.patch.dict("os.environ", {"GIT_CEILING_DIRECTORIES": d}):
            Path(d, "b").mkdir()
            found, note = vb.repo_file_findings(Path(d, "b"))
        self.assertEqual(found, [])
        self.assertIn("not a git checkout", note)

    def test_output_warns(self):
        self.track("hardware/fp-info-cache")
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertIsNone(vb.check_repo_files(self.repo))
        self.assertIn("(warning only): 1 finding(s)", out.getvalue())
        self.assertIn("    warning   tracked: hardware/fp-info-cache\n", out.getvalue())


class Template(unittest.TestCase):
    def test_passes_the_board_check(self):
        with tempfile.TemporaryDirectory() as d:
            Path(d, ".gitignore").write_text(TEMPLATE)
            problems: list[str] = []
            vb.check_gitignore(Path(d), problems)
        self.assertEqual(problems, [])


if __name__ == "__main__":
    unittest.main()
