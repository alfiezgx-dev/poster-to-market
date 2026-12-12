"""Public examples, editorial constraints and offline export checks."""
from pathlib import Path
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'skills' / 'poster-to-market' / 'scripts'))
from review import review
import demo

try:
    from direct import Scene, score, fit
    HAVE_TYPE = bool(shutil.which('fc-match'))
except ImportError:
    HAVE_TYPE = False


def brief(key):
    return ROOT / 'examples' / key / 'brief.json'


def text_of(xml):
    return ' '.join(ET.fromstring(xml).itertext())


class PublicExamples(unittest.TestCase):
    def test_source_ledgers(self):
        for name in ('flow','dusk'):
            data = json.loads(brief(name).read_text(encoding='utf-8'))
            self.assertEqual(review(data), [])
            self.assertNotIn('。。', data['source_zh'])

    def test_condition_is_bound(self):
        data = json.loads(brief('dusk').read_text(encoding='utf-8'))
        next(r for r in data['copy'] if r['id']=='kicker')['en']='AFTER DARK'
        self.assertTrue(any('decaf' in error for error in review(data)))

    def test_pending_excludes_success(self):
        data = json.loads(brief('flow').read_text(encoding='utf-8'))
        next(r for r in data['copy'] if r['id']=='pending')['en']='Approved by'
        self.assertTrue(any('banned' in error for error in review(data)))

    def test_existing_output_survives(self):
        with tempfile.TemporaryDirectory() as td:
            proof=Path(td,'poster.png')
            proof.write_bytes(b'original')
            p = subprocess.run([sys.executable, '-B', ROOT/'demo.py','flow','--out',td],
                               capture_output=True,text=True)
            self.assertNotEqual(p.returncode, 0)
            self.assertEqual(proof.read_bytes(),b'original')

    def test_unrelated_media_are_not_packed(self):
        path=ROOT/'site'/'artwork.js'
        data=path.read_text(encoding='utf-8')
        rows=data.splitlines()
        designs=json.loads(next(row for row in rows if row.startswith('window.PTM_ART='))[len('window.PTM_ART='):-1])
        self.assertEqual(set(designs),{'dusk','flow'})
        for svg in designs.values():
            tree=ET.fromstring(svg)
            self.assertEqual(tree.get('viewBox'),'0 0 1080 1350')
            for im in tree.iter('{http://www.w3.org/2000/svg}image'):
                self.assertTrue(im.get('{http://www.w3.org/1999/xlink}href','').startswith('data:image/png;base64,'))


@unittest.skipUnless(HAVE_TYPE, 'Pillow and Fontconfig needed for layout tests')
class Campaigns(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        original=os.environ.get('FONTCONFIG_FILE')
        def restore():
            if original is None:
                os.environ.pop('FONTCONFIG_FILE',None)
            else:
                os.environ['FONTCONFIG_FILE']=original
        self.addCleanup(restore)
        self.base=Path(self.tmp.name)
        demo.use_fonts(self.base,'dusk')

    def variant(self, name, **overrides):
        origin=brief(name)
        d=json.loads(origin.read_text(encoding='utf-8'))
        d['art'].update(overrides)
        for asset in origin.parent.glob('*.png'):
            shutil.copyfile(asset,self.base/asset.name)
        config=self.base/'variant.json'
        config.write_text(json.dumps(d),encoding='utf-8')
        return Scene(config)

    def test_invalid_state(self):
        with self.assertRaisesRegex(ValueError,'pending'):
            self.variant('flow',state='approved')

    def test_bad_origin(self):
        with self.assertRaises(ValueError):
            self.variant('dusk',origin=[-400,2200])

    def test_local_images_only(self):
        with self.assertRaisesRegex(ValueError,'beside or under'):
            self.variant('dusk',hero='../some-other-project/hero.png')

    def test_overflow(self):
        with self.assertRaisesRegex(ValueError,'Reflow'):
            fit('W'*40,192,'Inter',700,False,0,900)

    def test_steps_and_end_card(self):
        doc=Scene(brief('flow'))
        for t,n in ((.6,0),(1.82,1),(3.3,2),(6.2,3),(9.6,0)):
            text=text_of(doc.frame(round(t*24)))
            self.assertEqual(sum(k in text for k in ('Alex Li','Jo Lewis','Maya Shah')),n)
        self.assertIn('Book a demo',text)

    def test_editorial_timeline(self):
        doc=Scene(brief('dusk'))
        for t,phrase in ((1.7,'Dinner’s'),(6.25,'Stay for'),(9.8,'SHOP DECAF')):
            self.assertIn(phrase,text_of(doc.frame(int(t*24))))

    def test_static_cta_opt_in(self):
        self.assertNotIn('Book a demo', text_of(Scene(brief('flow')).frame(still=True)))
        self.assertIn('Book a demo',text_of(self.variant('flow',static_cta=True).frame(still=True)))

    def test_no_fake_audio(self):
        with self.assertRaises(ValueError):
            score(self.variant('flow',score='logo.png'))

if __name__=='__main__':
    unittest.main()
