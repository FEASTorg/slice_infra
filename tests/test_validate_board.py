"""Tests for scripts/validate_board.py. Run: python3 -m unittest discover tests"""

import importlib.util
import tempfile
import unittest
from pathlib import Path

SPEC = importlib.util.spec_from_file_location(
    "validate_board", Path(__file__).resolve().parent.parent / "scripts" / "validate_board.py"
)
validate_board = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(validate_board)


class StockLibraries(unittest.TestCase):
    # A sample of KiCad 10's stock symbol libraries, one per pattern the
    # old list lacked, plus a few it already had.
    STOCK = [
        "4xxx", "4xxx_IEEE", "74xGxx", "74xx", "74xx_IEEE", "Auxiliary_Items", "Buffer",
        "CPLD_Xilinx", "CPU", "CPU_NXP_IMX", "DSP_Texas", "Fiber_Optic", "FPGA_Lattice",
        "GPU", "LED", "Security", "Device", "power", "Connector_Generic", "Logic_LevelTranslator",
        "Ferrite_THT", "Panelization", "Rotary_Encoder",
    ]
    NOT_STOCK = ["KMLib_Boards_Modules", "KiCad-Master-Lib", "kml-custom", "BREAD_Slice"]
    # Names that only start like a stock library.
    NEAR_MISS = ["Connector_Custom", "Device_Mine", "PowerIC_Local", "LED_Matrix_Custom"]

    def test_stock_libraries_match(self):
        for lib in self.STOCK:
            with self.subTest(lib=lib):
                self.assertIn(lib, validate_board.STOCK)

    def test_other_libraries_do_not_match(self):
        for lib in self.NOT_STOCK + self.NEAR_MISS:
            with self.subTest(lib=lib):
                self.assertNotIn(lib, validate_board.STOCK)


DEVICE_SYM = """(kicad_symbol_lib
\t(symbol "FerriteBead_Small"
\t\t(symbol "FerriteBead_Small_0_1")
\t)
)
"""


class StockReferences(unittest.TestCase):
    """Stock library references must name a symbol or footprint that exists."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        self.sym = root / "symbols"
        self.fp = root / "footprints"
        self.hw = root / "board" / "hardware"
        self.sym.mkdir()
        (self.fp / "Resistor_SMD.pretty").mkdir(parents=True)
        self.hw.mkdir(parents=True)
        (self.sym / "Device.kicad_sym").write_text(DEVICE_SYM)
        (self.fp / "Resistor_SMD.pretty" / "R_0805_2012Metric.kicad_mod").write_text("(footprint)\n")

    def tearDown(self):
        self.tmp.cleanup()

    def problems(self, sch_lib_id=None, pcb_fp=None):
        if sch_lib_id:
            (self.hw / "b.kicad_sch").write_text(f'(kicad_sch (symbol (lib_id "{sch_lib_id}")))\n')
        if pcb_fp:
            (self.hw / "b.kicad_pcb").write_text(f'(kicad_pcb\n\t(footprint "{pcb_fp}"\n\t)\n)\n')
        out: list[str] = []
        validate_board.check_libraries(self.hw, {}, {}, out, self.sym, self.fp)
        return out

    def test_existing_stock_symbol_passes(self):
        self.assertEqual(self.problems(sch_lib_id="Device:FerriteBead_Small"), [])

    def test_missing_stock_symbol_fails(self):
        out = self.problems(sch_lib_id="Device:Ferrite_Bead_Small")
        self.assertEqual(len(out), 1)
        self.assertIn("Device:Ferrite_Bead_Small", out[0])

    def test_a_name_that_starts_like_a_stock_library_is_not_stock(self):
        out = self.problems(sch_lib_id="Device_Mine:X", pcb_fp="Resistor_SMD_Mine:X")
        self.assertEqual(len(out), 2, out)
        for line in out:
            self.assertIn("no such library", line)

    def test_sub_unit_name_is_not_a_symbol(self):
        self.assertEqual(len(self.problems(sch_lib_id="Device:FerriteBead_Small_0_1")), 1)

    def test_existing_stock_footprint_passes(self):
        self.assertEqual(self.problems(pcb_fp="Resistor_SMD:R_0805_2012Metric"), [])

    def test_missing_stock_footprint_fails(self):
        out = self.problems(pcb_fp="Resistor_SMD:R_0805_Missing")
        self.assertEqual(len(out), 1)
        self.assertIn("Resistor_SMD:R_0805_Missing", out[0])

    def test_stock_libraries_absent_keeps_skipping(self):
        out: list[str] = []
        (self.hw / "b.kicad_sch").write_text('(kicad_sch (symbol (lib_id "Device:Nope")))\n')
        validate_board.check_libraries(self.hw, {}, {}, out)
        self.assertEqual(out, [])


class Licences(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.repo = Path(tmp.name)
        (self.repo / "LICENSES").mkdir()
        for name in ("LICENSE", "LICENSES/GPL-3.0-or-later.txt", "LICENSES/CERN-OHL-S-2.0.txt"):
            (self.repo / name).write_text("text\n")
        (self.repo / "LICENSING.md").write_text(
            "[a](LICENSES/GPL-3.0-or-later.txt)\n[b](LICENSES/CERN-OHL-S-2.0.txt)\n"
        )

    def problems(self) -> list[str]:
        out: list[str] = []
        validate_board.check_licences(self.repo, out)
        return out

    def test_complete(self):
        self.assertEqual(self.problems(), [])

    def test_missing_file(self):
        for name in ("LICENSE", "LICENSING.md", "LICENSES/CERN-OHL-S-2.0.txt"):
            with self.subTest(name=name):
                text = (self.repo / name).read_text()
                (self.repo / name).unlink()
                self.assertEqual([p.split(":")[0] for p in self.problems()], [name])
                (self.repo / name).write_text(text)

    def test_licensing_names_no_text(self):
        (self.repo / "LICENSING.md").write_text("All rights reserved.\n")
        self.assertEqual(self.problems(), ["LICENSING.md: names no licence text in LICENSES/"])

    def test_manifest_licence_without_text(self):
        (self.repo / "grain.yaml").write_text(
            "license:\n  hardware: CERN-OHL-S-2.0 OR MIT\n  firmware: null\n  docs: CC-BY-4.0\n"
        )
        self.assertEqual(
            self.problems(),
            [f"LICENSES/{x}.txt: missing, but grain.yaml names it" for x in ("MIT", "CC-BY-4.0")],
        )

    def test_manifest_without_licence(self):
        (self.repo / "slice.yaml").write_text('schema_version: "2.5"\n')
        self.assertEqual(self.problems(), [])


if __name__ == "__main__":
    unittest.main()
