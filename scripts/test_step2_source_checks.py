"""Software and recorded-scope checks, not independent scientific verification."""
import ast
import csv
import hashlib
import json
from pathlib import Path
import unittest
from audit_source_fields_step2 import parse_lepo,zerlasiran_cells

ROOT=Path(__file__).resolve().parents[1]


class Step2Checks(unittest.TestCase):
    def test_lepo_NA_preserves_column_alignment(self):
        source=' Day 2 Day 4 Day 8\n 4 mg (n=6) -1 (-2, 0) NA -3 (-4, -2)a\n'
        cells=parse_lepo(source)
        self.assertEqual(cells[('4',2)],(-1.,-2.,0.,False))
        self.assertIsNone(cells[('4',4)])
        self.assertEqual(cells[('4',8)],(-3.,-4.,-2.,True))

    def test_unlabelled_values_fail(self):
        with self.assertRaises(ValueError):
            parse_lepo(' Day 2 Day 4\n 4 mg (n=6) -1 (-2, 0) -3 (-4, -2) 9 (8, 10)\n')

    def test_source_layout_fails_closed(self):
        with self.assertRaises(ValueError):
            zerlasiran_cells(' 100 (90,110) 200 (190,210)\n Day 7 unexpected layout\n',('300','600'))

    def test_extractors_do_not_load_stored_coordinates(self):
        for filename in ('extract_olpasiran_cap_midpoints.py','extract_olpasiran_cap_midpoints_v2.py'):
            text=(ROOT/'scripts'/filename).read_text()
            ast.parse(text)
            self.assertNotIn('olpasiran_sohn_figure3_pixels.csv',text)
            self.assertNotIn('DictReader',text)
            self.assertIn('locked_reading.json',text)

    def test_locked_v1_and_v2_preserved(self):
        for version in ('v1','v2'):
            directory=ROOT/'outputs/source_audit_2026-11-30'/f'olpasiran_cap_midpoints_{version}'
            if not directory.exists():self.skipTest('Private extraction audit is not distributed in this package')
            metadata=json.loads((directory/'locked_reading.json').read_text())
            self.assertEqual(hashlib.sha256((directory/'reading.csv').read_bytes()).hexdigest(),metadata['reading_sha256'])
            self.assertTrue(metadata['prior_exposure_to_figure'])
            self.assertFalse(metadata['prior_coordinates_loaded_by_extractor'])

    def test_no_imputed_complete_high_dose_curve(self):
        path=ROOT/'outputs/source_audit_2026-11-30/olpasiran_cap_midpoints_v2/comparison_summary.json'
        if not path.exists():self.skipTest('Private comparison not distributed in this package')
        summary=json.loads(path.read_text())
        self.assertEqual(summary['accepted_points'],31)
        self.assertEqual(len(summary['unresolved_points']),4)
        for row in summary['cohort_comparisons']:
            if int(row['dose_mg'])>=75:
                self.assertIsNone(row['separate_average_pct'])
                self.assertEqual(row['status'],'incomplete_no_full_window_average')


if __name__=='__main__':unittest.main()
