#!/usr/bin/env python3
"""Build the docs outputs of a list of KiCad boards, laid out as a Pages site.

For each board, KiBot makes the outputs of kibot/docs.kibot.yaml:

    <project dir>/kibot/PCB.pdf
    <project dir>/kibot/Schematic.pdf        when a schematic of the board's name is beside it
    <project dir>/kibot/<board>-ibom.html    when the board asks for one
    <project dir>/renders/board_top.png and board_bottom.png

and outputs.json lists them, one entry per board. A board that yields less than this fails the run,
after the other boards are built. Runs in the KiBot image (.github/workflows/kibot-docs.yml), on the
standard library alone.

Usage:
    build_docs.py --projects '[{"path": "widgets/x/x.kicad_pcb", "ibom": true}]'
                  --repo protokit --commit <sha> --out _docs [--root .]
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import tempfile
import time
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path, PurePosixPath

CONFIG = Path(__file__).resolve().parent.parent / "kibot" / "docs.kibot.yaml"
RENDERS = {"board_top_png": "board_top.png", "board_bottom_png": "board_bottom.png"}


@dataclass(frozen=True)
class Project:
    pcb: PurePosixPath  # relative to the repo root
    ibom: bool = False

    @property
    def folder(self) -> str:
        """The board's folder, "" for the repo root."""
        return "" if self.pcb.parent == PurePosixPath(".") else self.pcb.parent.as_posix()


def read_projects(text: str, root: Path) -> list[Project]:
    """The boards to build. Raises ValueError on a list that cannot be built as it stands."""
    data = json.loads(text)
    if not isinstance(data, list) or not data:
        raise ValueError("projects is not a list of boards")
    projects: list[Project] = []
    for entry in data:
        if not isinstance(entry, dict) or not isinstance(entry.get("path"), str) or set(entry) - {"path", "ibom"}:
            raise ValueError(f'not {{"path": ..., "ibom": ...}}: {entry!r}')
        if not isinstance(entry.get("ibom", False), bool):
            raise ValueError(f"ibom is not true or false: {entry!r}")
        pcb = PurePosixPath(entry["path"])
        if pcb.is_absolute() or ".." in pcb.parts or pcb.suffix != ".kicad_pcb":
            raise ValueError(f"not a .kicad_pcb inside the repo: {pcb}")
        if not (root / pcb).is_file():
            raise ValueError(f"no such board: {pcb}")
        projects.append(Project(pcb, entry.get("ibom", False)))
    folders = [p.folder for p in projects]
    shared = sorted({f or "." for f in folders if folders.count(f) > 1})
    if shared:
        raise ValueError(f"two boards in one folder would overwrite each other: {', '.join(shared)}")
    return projects


def wanted(project: Project, root: Path) -> dict[str, str]:
    """Each KiBot output to make for the board, and the file it writes."""
    files = {"print_pcb": "PCB.pdf"}
    if (root / project.pcb).with_suffix(".kicad_sch").is_file():
        files["print_sch"] = "Schematic.pdf"
    if project.ibom:
        files["interactive_bom"] = f"{project.pcb.stem}-ibom.html"
    return files | RENDERS


def build(project: Project, root: Path, out: Path, kibot: str = "kibot") -> dict:
    """Build one board into out, and return its outputs.json entry. Raises RuntimeError if a file is missing."""
    files = wanted(project, root)
    pcb = root / project.pcb
    with tempfile.TemporaryDirectory() as tmp:
        command = [kibot, "-c", str(CONFIG), "-b", str(pcb), "-d", tmp]
        if "print_sch" in files:
            command += ["-e", str(pcb.with_suffix(".kicad_sch"))]
        run = subprocess.run([*command, *files], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        missing = [f for f in files.values() if not (Path(tmp) / f).is_file() or not (Path(tmp) / f).stat().st_size]
        if run.returncode or missing:
            print(run.stdout)
            raise RuntimeError(f"kibot exited {run.returncode}; missing: {', '.join(missing) or 'nothing'}")
        entry: dict = {"path": project.folder, "board": project.pcb.stem, "outputs": [], "renders": []}
        for name, file in files.items():
            kind, folder = ("renders", "renders") if name in RENDERS else ("outputs", "kibot")
            target = PurePosixPath(project.folder, folder, file)
            (out / target).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(Path(tmp) / file, out / target)
            entry[kind].append(target.as_posix())
    return entry


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Build the docs outputs of a list of KiCad boards.")
    ap.add_argument("--projects", required=True, help="JSON list of {path, ibom}, paths relative to --root")
    ap.add_argument("--root", type=Path, default=Path("."), help="the repo the boards are in")
    ap.add_argument("--repo", required=True)
    ap.add_argument("--commit", required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--kibot", default="kibot", help="the KiBot command")
    args = ap.parse_args(argv)

    root = args.root.resolve()
    try:
        projects = read_projects(args.projects, root)
    except ValueError as e:
        print(f"build_docs: {e}")
        return 2
    args.out.mkdir(parents=True, exist_ok=True)
    entries, failed = [], []
    start = time.monotonic()
    for project in projects:
        began = time.monotonic()
        try:
            entries.append(build(project, root, args.out, args.kibot))
            result = "built"
        except RuntimeError as e:
            failed.append(f"{project.pcb}: {e}")
            result = "FAILED"
        print(f"{time.monotonic() - began:7.1f} s  {result}  {project.pcb}", flush=True)
    print(f"{time.monotonic() - start:7.1f} s  {len(entries)} of {len(projects)} boards")
    if failed:
        print(*failed, sep="\n")
        return 1
    manifest = {
        "repo": args.repo,
        "commit": args.commit,
        "built": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "projects": entries,
    }
    (args.out / "outputs.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
