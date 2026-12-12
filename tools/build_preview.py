"""Bundle the two public designs for a local browser without a web server."""
from base64 import b64encode
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'skills' / 'poster-to-market' / 'scripts'))
from direct import Scene

def bundle():
    art = {key:Scene(ROOT / 'examples' / key / 'brief.json').frame(still=True) for key in ('dusk','flow')}
    fonts = {f.name:'data:font/ttf;base64,'+b64encode(f.read_bytes()).decode('ascii')
             for f in sorted((ROOT / 'site' / 'fonts').glob('*.ttf'))}
    return ('// Generated from the example briefs by tools/build_preview.py\n'
            + 'window.PTM_ART=' + json.dumps(art,ensure_ascii=True,separators=(',',':')) + ';\n'
            + 'window.PTM_FONTS=' + json.dumps(fonts,ensure_ascii=True,separators=(',',':')) + ';\n')

if __name__ == '__main__':
    (ROOT / 'site' / 'artwork.js').write_text(bundle(),encoding='utf-8')
