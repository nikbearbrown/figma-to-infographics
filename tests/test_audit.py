import csv
import io
import json
import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from audit import contrast, report, table
from fti import layout,validate

class Audit(unittest.TestCase):
    def setUp(self):
        self.s=validate(json.loads(Path('examples/completion-rates.json').read_text()))
    def test_checks_do_not_claim_human_passes(self):
        rows={f['rule']:f for f in report(self.s,layout(self.s))['findings']}
        self.assertEqual(rows['FI-01']['status'],'pass')
        self.assertEqual(rows['FI-02']['status'],'pass')
        self.assertEqual(rows['FI-11']['status'],'pass')
        for key in ['FI-05','FI-12','FI-13','FI-15']:
            self.assertEqual(rows[key]['status'],'pending')
    def test_csv_distinguishes_missing_and_zero(self):
        self.s['items'][0]['numerator']=None
        self.s['items'][1]['numerator']=0
        a,b=list(csv.DictReader(io.StringIO(table(self.s))))
        self.assertEqual((a['status'],a['rate_percent']),('not reported',''))
        self.assertEqual((b['status'],b['rate_percent']),('reported','0.00'))
        self.assertEqual(b['denominator'],'48')
    def test_invalid_date_and_model_contrast(self):
        self.s['source_date']='2026-02-30'
        self.s['primary_outcome']='style'
        findings={x['rule']:x['status'] for x in report(self.s,layout(self.s))['findings']}
        self.assertEqual((findings['FI-01'],findings['FI-02']),('review','review'))
        self.assertAlmostEqual(contrast('#000000','#FFFFFF'),21)
