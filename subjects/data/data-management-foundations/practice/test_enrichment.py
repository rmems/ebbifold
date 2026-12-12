"""Run enrichment contracts with their own tables."""
from contextlib import closing, redirect_stdout
from importlib.util import module_from_spec, spec_from_file_location
from io import StringIO
import json
from pathlib import Path
import sqlite3
import unittest

ENRICHMENT = Path(__file__).resolve().parents[1] / "enrichment"
MODULE = spec_from_file_location("ebbifold_dataset_fixtures", ENRICHMENT / "datasets.py")
datasets = module_from_spec(MODULE)
MODULE.loader.exec_module(datasets)


class EnrichmentContracts(unittest.TestCase):
    def test_enrichment_entry_points(self):
        cases = sorted(ENRICHMENT.rglob("sql/contract.json"))
        self.assertTrue(cases)
        for contract in cases:
            with self.subTest(contract=contract.parent.parent.name):
                spec = json.loads(contract.read_text(encoding="utf-8"))
                starter = contract.with_name("starter.sql").read_text(encoding="utf-8")
                with closing(sqlite3.connect(":memory:")) as database, redirect_stdout(StringIO()):
                    datasets.build(spec["fixture"], database)
                    self.assertEqual(datasets.preview(database, spec["preview"]), 0)
                    self.assertEqual(datasets.check(database, spec, starter), 2)
                    self.assertEqual(datasets.check(database, spec, "SELECT -1"), 1)
