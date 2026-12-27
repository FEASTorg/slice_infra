"""Check the artifact kibot-docs-test.yml builds from tests/fixtures/docs. Usage: python3 docs_artifact.py <folder>"""

import json
import sys
from pathlib import Path

EXPECTED = {
    "tests/fixtures/docs/with-schematic": ["PCB.pdf", "Schematic.pdf", "with-schematic-ibom.html"],
    "tests/fixtures/docs/no-schematic": ["PCB.pdf", "no-schematic-ibom.html"],
    "generated/plain": ["PCB.pdf"],
}
STARTS = {".pdf": b"%PDF-", ".png": b"\x89PNG", ".html": b"<!DOCTYPE html>"}


def problems(site: Path) -> list[str]:
    found = []
    manifest = json.loads((site / "outputs.json").read_text())
    listed = [f for p in manifest["projects"] for f in p["outputs"] + p["renders"]]
    files = {f.relative_to(site).as_posix() for f in site.rglob("*") if f.is_file()} - {"outputs.json"}
    want = {f"{d}/kibot/{f}" for d, names in EXPECTED.items() for f in names}
    want |= {f"{d}/renders/board_{side}.png" for d in EXPECTED for side in ("top", "bottom")}
    if files != want:
        found.append(f"files: missing {sorted(want - files)}, unexpected {sorted(files - want)}")
    if sorted(listed) != sorted(files):
        found.append(f"outputs.json lists {sorted(listed)}")
    if [p["path"] for p in manifest["projects"]] != list(EXPECTED):
        found.append(f"projects: {[p['path'] for p in manifest['projects']]}")
    for f in sorted(files):
        if not (site / f).read_bytes().lstrip().startswith(STARTS[Path(f).suffix]):
            found.append(f"{f}: not a {Path(f).suffix} file")
    return found


if __name__ == "__main__":
    out = problems(Path(sys.argv[1]))
    print(*(out or ["OK"]), sep="\n")
    sys.exit(bool(out))
