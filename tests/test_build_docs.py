"""Tests for scripts/build_docs.py and kibot/docs.kibot.yaml. Run: python3 -m unittest discover tests"""

import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import build_docs  # noqa: E402

# Stands in for KiBot: writes each named output's file, except those in SKIP, and logs its arguments.
FAKE = """#!{python}
import json, pathlib, sys
a = sys.argv[1:]
opts = dict(zip(a[:-1], a[1:]))
stem = pathlib.Path(opts["-b"]).stem
files = {{"print_pcb": "PCB.pdf", "print_sch": "Schematic.pdf", "interactive_bom": stem + "-ibom.html",
         "board_top_png": "board_top.png", "board_bottom_png": "board_bottom.png"}}
here = pathlib.Path(__file__).parent
with open(here / "log", "a") as log:
    log.write(json.dumps([stem, "-e" in a, [x for x in a if x in files]]) + "\\n")
skip = json.loads((here / "skip").read_text()) if (here / "skip").exists() else {{}}
for name in files:
    if name in a and name not in skip.get(stem, []):
        (pathlib.Path(opts["-d"]) / files[name]).write_text("" if name in skip.get("empty", []) else stem)
sys.exit(skip.get("exit", 0))
"""


class BuildDocs(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        self.root, self.out = self.tmp / "repo", self.tmp / "site"
        for name in ("a/x.kicad_pcb", "a/x.kicad_sch", "b/c/y.kicad_pcb", "z.kicad_pcb"):
            (self.root / name).parent.mkdir(parents=True, exist_ok=True)
            (self.root / name).write_text("")
        self.kibot = self.tmp / "kibot"
        self.kibot.write_text(FAKE.format(python=sys.executable))
        self.kibot.chmod(0o755)

    def run_main(self, projects: object) -> tuple[int, str]:
        text = projects if isinstance(projects, str) else json.dumps(projects)
        printed = io.StringIO()
        with contextlib.redirect_stdout(printed):
            code = build_docs.main(
                ["--projects", text, "--root", str(self.root), "--repo", "r", "--commit", "abc"]
                + ["--out", str(self.out), "--kibot", str(self.kibot)]
            )
        return code, printed.getvalue()

    def files(self) -> set[str]:
        return {f.relative_to(self.out).as_posix() for f in self.out.rglob("*") if f.is_file()}

    def test_site(self):
        boards = [{"path": "a/x.kicad_pcb", "ibom": True}, {"path": "b/c/y.kicad_pcb", "ibom": True}]
        code, printed = self.run_main([*boards, {"path": "z.kicad_pcb"}])
        self.assertEqual(code, 0, printed)
        manifest = json.loads((self.out / "outputs.json").read_text())
        self.assertEqual((manifest["repo"], manifest["commit"]), ("r", "abc"))
        self.assertRegex(manifest["built"], r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ$")
        self.assertEqual(
            manifest["projects"],
            [
                {
                    "path": "a",
                    "board": "x",
                    "outputs": ["a/kibot/PCB.pdf", "a/kibot/Schematic.pdf", "a/kibot/x-ibom.html"],
                    "renders": ["a/renders/board_top.png", "a/renders/board_bottom.png"],
                },
                {
                    "path": "b/c",
                    "board": "y",
                    "outputs": ["b/c/kibot/PCB.pdf", "b/c/kibot/y-ibom.html"],
                    "renders": ["b/c/renders/board_top.png", "b/c/renders/board_bottom.png"],
                },
                {
                    "path": "",
                    "board": "z",
                    "outputs": ["kibot/PCB.pdf"],
                    "renders": ["renders/board_top.png", "renders/board_bottom.png"],
                },
            ],
        )
        listed = {f for p in manifest["projects"] for f in p["outputs"] + p["renders"]}
        self.assertEqual(self.files(), listed | {"outputs.json"})
        for board in ("a/x", "b/c/y", "z"):
            self.assertRegex(printed, rf"\d\.\d s  built  {board}\.kicad_pcb")
        # The schematic is named only where there is one.
        log = [json.loads(line) for line in (self.tmp / "log").read_text().splitlines()]
        self.assertEqual([(stem, has) for stem, has, _ in log], [("x", True), ("y", False), ("z", False)])

    def test_missing_output_fails_after_the_other_boards(self):
        for skip in ({"x": ["board_top_png"]}, {"x": ["print_pcb"]}, {"x": ["interactive_bom"]}, {"x": ["print_sch"]}):
            with self.subTest(skip=skip):
                (self.tmp / "skip").write_text(json.dumps(skip))
                code, printed = self.run_main([{"path": "a/x.kicad_pcb", "ibom": True}, {"path": "z.kicad_pcb"}])
                self.assertEqual(code, 1)
                self.assertIn("a/x.kicad_pcb: kibot exited 0; missing:", printed)
                self.assertIn("built  z.kicad_pcb", printed)
                self.assertFalse((self.out / "outputs.json").exists())

    def test_empty_output_or_kibot_error_fails(self):
        for skip in ({"empty": ["print_pcb"]}, {"exit": 3}):
            with self.subTest(skip=skip):
                (self.tmp / "skip").write_text(json.dumps(skip))
                self.assertEqual(self.run_main([{"path": "z.kicad_pcb"}])[0], 1)

    def test_refused_lists(self):
        (self.root / "a/x2.kicad_pcb").write_text("")
        (self.tmp / "out.kicad_pcb").write_text("")
        for projects, why in (
            ("nonsense", "Expecting value"),
            ([], "not a list of boards"),
            ({"path": "z.kicad_pcb"}, "not a list of boards"),
            (["z.kicad_pcb"], "not {"),
            ([{"path": "z.kicad_pcb", "iBOM": True}], "not {"),
            ([{"path": "z.kicad_pcb", "ibom": "yes"}], "ibom is not true or false"),
            ([{"path": "../out.kicad_pcb"}], "inside the repo"),
            ([{"path": str(self.root / "z.kicad_pcb")}], "inside the repo"),
            ([{"path": "a/x.kicad_sch"}], "inside the repo"),
            ([{"path": "nope.kicad_pcb"}], "no such board"),
            ([{"path": "a/x.kicad_pcb"}, {"path": "a/x2.kicad_pcb"}], "overwrite each other: a"),
        ):
            with self.subTest(projects=projects):
                code, printed = self.run_main(projects)
                self.assertEqual(code, 2)
                self.assertIn(why, printed)
        self.assertFalse(self.out.exists())


class Config(unittest.TestCase):
    config = next(yaml.safe_load_all(build_docs.CONFIG.read_text()))

    def test_outputs_are_the_script_s(self):
        outputs = {o["name"]: o for o in self.config["outputs"]}
        project = build_docs.Project(build_docs.PurePosixPath("b.kicad_pcb"), True)
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "b.kicad_sch").write_text("")
            files = build_docs.wanted(project, Path(d))
        self.assertEqual(set(outputs), set(files))
        for name, file in files.items():
            options = outputs[name]["options"]
            pattern = options.get("output") or options["output_name"]
            self.assertEqual(pattern.replace("%f", "b").replace("%x", "html"), file)

    def test_no_checks(self):
        self.assertEqual(set(self.config["preflight"]), {"set_text_variables"})

    def test_options_match_the_board_template(self):
        template = next(yaml.safe_load_all((ROOT / "templates" / "config.kibot.2layer.yaml").read_text()))
        theirs = {o["name"]: o for o in template["outputs"]}
        for output in self.config["outputs"]:
            if output["name"] != "interactive_bom":
                with self.subTest(output=output["name"]):
                    same = theirs[output["name"]]
                    self.assertEqual((output["type"], output["options"]), (same["type"], same["options"]))


if __name__ == "__main__":
    unittest.main()
