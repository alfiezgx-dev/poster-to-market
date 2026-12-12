"""Smoke tests that need no FFmpeg or access to a network."""
import json
from pathlib import Path
import sys
import tempfile
import unittest
from xml.etree import ElementTree

P = Path(__file__).resolve().parents[1] / 'skills' / 'poster-to-market'
if (P / 'scripts/poster.py').is_file():
    sys.path.insert(0, str(P / 'scripts'))
from poster import ASSETS, Layout, render
from review import review


class Production(unittest.TestCase):
    def test_scoped_claims(self):
        for i, claim in [(1,'Up to 80 km.'),(2,'3 kg per hook.')]:
            data = json.loads((ASSETS / 'fleet.json').read_text(encoding='utf-8'))
            self.assertEqual(review(data), [])
            data['copy'][i]['en'] = claim
            self.assertTrue(review(data))

    def test_example_stills(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            render(Layout(ASSETS/'bakery.json'),out,False,True)
            en = ElementTree.parse(out/'poster-en.svg').getroot()
            zh = ElementTree.parse(out/'source-zh.svg').getroot()
            self.assertEqual(en.attrib['viewBox'],'0 0 1080 1350')
            self.assertIn('The bakery run,',''.join(en.itertext()))
            self.assertIn('买面包',''.join(zh.itertext()))

    def test_basket_action(self):
        layout = Layout(ASSETS/'bakery.json')
        for t,alpha in ((1,'0.000'),(3,'1.000')):
            root = ElementTree.fromstring(layout.frame(t,video=True))
            self.assertEqual(root.attrib['height'],'1920')
            bag = root.find(".//*[@id='groceries']")
            self.assertEqual(bag.attrib['opacity'],alpha)
        self.assertIn('Book a test ride',layout.frame(9,video=True))

    def test_example_brand_lock(self):
        data = json.loads((ASSETS/'bakery.json').read_text(encoding='utf-8'))
        data['copy'][2]['en']='My bakery run'
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'copy.json'
            path.write_text(json.dumps(data),encoding='utf-8')
            with self.assertRaisesRegex(ValueError,'illustration'):
                Layout(path)


if __name__ == '__main__':
    unittest.main()
