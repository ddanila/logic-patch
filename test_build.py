import csv
import json
import unittest
from itertools import product
from pathlib import Path
from xml.etree import ElementTree

from fabrication import drills, limits, rectangle
from variants import OUT, select


class Assembly(unittest.TestCase):
    def test_options(self):
        for bits in product([True, False], repeat=6):
            banks = [n + 1 for n in range(4) if bits[n]]
            fit = select(banks, bits[4], bits[5], 1)
            self.assertEqual(
                len(fit), 14 + 26 * len(banks) + 20 * bits[4] + 24 * bits[5]
            )
            self.assertTrue(
                {"J21", "D9", "F1", "SW10", "C6", "J18", "J19"} <= fit.keys()
            )
            self.assertFalse(any(r.startswith("JP") or r == "J20" for r in fit))
            for i, on in enumerate(bits[:5], 1):
                for ref in (f"U{i}", f"C{i}", f"RN{2 * i - 1}", f"J{2 * i - 1}"):
                    self.assertEqual(ref in fit, on)
                if i < 5:
                    for ref in (
                        f"RN{2 * i}",
                        f"J{2 * i}",
                        *(f"R{i}{p:02}" for p in range(1, 21)),
                    ):
                        self.assertEqual(ref in fit, on)
            for i in range(8):
                for ref in [f"D{i + 1}", f"R9{i}2"]:
                    self.assertEqual(ref in fit, bits[4])
                for ref in [f"SW{i + 1}", f"R9{i}3", f"J{10 + i}"]:
                    self.assertEqual(ref in fit, bits[5])

    def test_invalid(self):
        for banks in ([1, 1], [0], [5], [True]):
            with self.assertRaises(ValueError):
                select(banks, True, True, 1)
        with self.assertRaises(ValueError):
            select([], False, False, -1)

    def test_exports(self):
        variants = json.loads(Path("variants.json").read_text())
        with (OUT / "shopping.csv").open() as f:
            shopping = list(csv.DictReader(f))
        for row in shopping:
            self.assertEqual(sum(int(row[n]) for n in variants), int(row["Total"]))
        for name, options in variants.items():
            with (OUT / f"{name}.csv").open() as f:
                rows = list(csv.DictReader(f))
            refs = [r for row in rows for r in row["Refs"].split()]
            self.assertCountEqual(refs, select(**options).keys())
            self.assertEqual(len(refs), sum(int(r["Qty"]) for r in rows))
            self.assertEqual(
                len(refs) * options["quantity"], sum(int(r[name]) for r in shopping)
            )
            ElementTree.parse(OUT / f"{name}.svg")


class Fabrication(unittest.TestCase):
    def test_limits(self):
        config = json.loads(Path("jlc.json").read_text())
        good = {
            "size": (100, 100),
            "holes": 1500,
            "diameter": 0.3,
            "track": 0.25,
            "gap": 0.2,
        }
        limits(config, **good)
        for key, bad in {
            "size": (100.05, 100),
            "holes": 1501,
            "diameter": 0.29,
            "track": 0.24,
            "gap": 0.19,
        }.items():
            with self.subTest(key=key), self.assertRaises(ValueError):
                limits(config, **(good | {key: bad}))

    def test_cut(self):
        points = [(0, 0), (100, 0), (100, 100), (0, 100)]
        edges = list(zip(points, points[1:] + points[:1]))
        self.assertEqual(rectangle(edges), (100, 100))
        with self.assertRaises(ValueError):
            rectangle(edges + [((50, 0), (50, 100))])
        with self.assertRaises(ValueError):
            rectangle(edges * 2)

    def test_drill(self):
        data = "METRIC\nG90\nT1C0.300\nT1\nX65.24Y-89.0\nM30"
        self.assertEqual(drills(data), {(65240000, 89000000, 300000): 1})
        with self.assertRaises(ValueError):
            drills(data + "\nG85")


if __name__ == "__main__":
    unittest.main()
