import json
import sys
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from fti import alternative, figma, layout, svg, validate, rate

class Infographic(unittest.TestCase):
    def test_examples(self):
        for f in Path('examples').glob('*.json'):
            s=validate(json.loads(f.read_text()))
            d=layout(s)
            root=ET.fromstring(svg(s,d))
            self.assertIn('role',root.attrib)
            self.assertIn('createText()',figma(s,d))
            self.assertIn(s['source'],alternative(s))
            self.assertEqual(d['width'],1000)
    def test_rates(self):
        self.assertEqual(rate({'numerator':24,'denominator':48}),'50% (24/48)')
        self.assertEqual(rate({'numerator':None,'denominator':48}),'Not reported')
        s=json.loads(Path('examples/completion-rates.json').read_text())
        for n,d in [(5,3),(0,0),(True,10),(1.5,8)]:
            s['items'][0].update(numerator=n,denominator=d)
            with self.assertRaises(ValueError):validate(s)
    def test_alternative_structures(self):
        s={'title':'Test','takeaway':'Test takeaway','source':'Synthetic','items':[{'label':'A','detail':'Before','date':'Day 1'},{'label':'B','detail':'After','date':'Day 2'}]}
        comparison=layout(validate(dict(s,layout='comparison')))
        timeline=layout(validate(dict(s,layout='timeline')))
        self.assertNotEqual(comparison['height'],timeline['height'])
        self.assertIn('ORDER ONLY',svg(dict(s,layout='timeline'),timeline))
    def test_escapes_text(self):
        s=json.loads(Path('examples/design-review.json').read_text())
        s['title']='A & B < C'
        ET.fromstring(svg(s,layout(validate(s))))
