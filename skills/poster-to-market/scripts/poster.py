#!/usr/bin/env python3
"""Offline poster and timed SVG scene renderer. Python 3.9+.

Use the bundled illustration or trusted local raster assets. Copy is written
by the editor and checked before any export. This script never calls a model.
"""
import argparse
import base64
from html import escape
import json
from functools import lru_cache
from io import BytesIO
from math import cos, pi
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

from coast import coast
from review import review

ASSETS = Path(__file__).resolve().parents[1] / 'assets'
INK, PAPER, RED = '#113738', '#fff4db', '#f74925'
FPS, SECONDS = 30, 10
LIMIT = {'brand':12,'model':22,'headline':17,'accent':14,'cta':20,'hook':16,'proof':16}


def ease(t, a, b):
    return .5 - .5 * cos(pi * min(1., max(0., (t-a)/(b-a))))


@lru_cache(maxsize=128)
def fit(value, size, style, max_width, space):
    from PIL import ImageFont
    face = 'LiberationSerif-Italic.ttf' if style == 'italic' else 'LiberationSans-Bold.ttf'
    try:
        font = ImageFont.truetype(face, 200)
        width = max(font.getlength(value), font.getbbox(value)[2]) / 200
    except OSError:
        # Without the specified face, err on the side of extra space.
        width = sum(.36 if c == ' ' else 1.06 for c in value)
    available = max_width - max(space, 0) * len(value)
    computed = min(size, int(available / max(.05, width)))
    if computed < min(29, size) or computed < .53 * size:
        raise ValueError(f'Line too wide for this layout: {value!r}. Reflow it or use a custom placement.')
    return computed


def txt(x, y, value, size, colour=INK, *, align='start', style='bold', space=0, width=None):
    if width:
        original = size
        size = fit(value, size, style, width, space)
        if space < 0:
            space = round(space*size/original, 2)
    font = 'Liberation Serif, Times New Roman, serif' if style=='italic' else 'Liberation Sans, Arial, sans-serif'
    weight = '700' if style=='bold' else '400'
    tilt = 'italic' if style=='italic' else 'normal'
    return (f'<text x="{x}" y="{y}" text-anchor="{align}" font-size="{size}" '
            f'fill="{colour}" font-family="{font}" font-style="{tilt}" font-weight="{weight}" '
            f'letter-spacing="{space}">{escape(value)}</text>')


def raster(base, name):
    """Embed a local PNG/JPEG only. No fetching, active SVG, or absolute paths."""
    if not isinstance(name,str) or not name:
        raise ValueError('Provide the name of a local PNG or JPEG')
    path = (base/name).resolve()
    if Path(name).is_absolute() or not path.is_relative_to(base.resolve()):
        raise ValueError('Keep images beside or under the brief')
    if not path.is_file() or path.stat().st_size>4_000_000:
        raise ValueError('Expected an existing PNG/JPEG of at most 4 MB')
    raw = path.read_bytes()
    if raw.startswith(b'\x89PNG\r\n\x1a\n'):
        mime = 'png'
    elif raw.startswith(b'\xff\xd8\xff'):
        mime = 'jpeg'
    else:
        raise ValueError('Only PNG/JPEG artwork is supported')
    try:
        from PIL import Image
    except ImportError as err:
        raise ValueError('Product mode requires Pillow 9.2 or newer for image checks and text fitting') from err
    try:
        with Image.open(BytesIO(raw), formats=['PNG','JPEG']) as check:
            if check.width*check.height > 32_000_000 or getattr(check,'n_frames',1) != 1:
                raise ValueError('Use a single image up to 32 megapixels')
            check.verify()
        with Image.open(BytesIO(raw), formats=['PNG','JPEG']) as img:
            img.load()
            if img.getexif().get(274,1) != 1:
                raise ValueError('Apply image orientation before rendering')
            if img.convert('RGBA').getchannel('A').getbbox() is None:
                raise ValueError('Artwork is fully transparent')
    except (OSError,ValueError,SyntaxError,Image.DecompressionBombError) as err:
        raise ValueError(f'Invalid asset {name}: {err}') from err
    return 'data:image/'+mime+';base64,'+base64.b64encode(raw).decode('ascii')


def place(uri,x,y,w,h,anchor='xMidYMid'):
    return (f'<image x="{x}" y="{y}" width="{w}" height="{h}" '
            f'preserveAspectRatio="{anchor} meet" xlink:href="{uri}"/>')


def colour(value):
    if not isinstance(value,str) or not re.fullmatch(r'#[0-9a-fA-F]{6}',value):
        raise ValueError('Use #rrggbb colours')
    return value


class Layout:
    def __init__(self, path):
        data=json.loads(path.read_text(encoding='utf-8-sig'))
        issues=review(data)
        if issues:
            raise ValueError('\n'.join(issues))
        self.c={r['id']: r['en'] for r in data['copy']}
        for key,cap in LIMIT.items():
            if key not in self.c or len(self.c[key])>cap or any(ord(v)<32 for v in self.c[key]):
                raise ValueError(f'Provide one {key} line of at most {cap} characters or design a wider layout')
        art=data.get('art',{})
        if not isinstance(art,dict):
            raise ValueError('art must be an object')
        self.demo=art.get('mode')=='illustration'
        if art.get('score') not in (None,'@demo'):
            raise ValueError('Omit score for silent video, or set it to @demo')
        self.music=art.get('score')=='@demo'
        if self.demo:
            if data!=json.loads((ASSETS/'bakery.json').read_text(encoding='utf-8')):
                raise ValueError('The illustration is reserved for the fictional LOOPWICK P1')
            self.bike=(ASSETS/'bike.svg').read_text(encoding='utf-8')
            self.ink,self.paper,self.tint=INK,PAPER,RED
        elif art.get('mode')=='product':
            self.photo=raster(path.parent,art.get('product'))
            self.logo=raster(path.parent,art.get('logo'))
            self.detail=raster(path.parent,art['detail']) if art.get('detail') else None
            self.ink=colour(art.get('ink',INK))
            self.paper=colour(art.get('paper',PAPER))
            self.tint=colour(art.get('accent',RED))
        else:
            raise ValueError('Choose art.mode product, or illustration with the example only')

    def brand(self,x,y,scale=1):
        if not self.demo:
            return place(self.logo,x,y-46*scale,355*scale,64*scale,'xMinYMid')
        mark='<path fill="none" stroke="#113738" stroke-width="8" d="M29 20C-5 60 -8 -9 18 6L46 32C72 47 70 -21 36 17"/>'
        return f'<g transform="translate({x} {y-37*scale}) scale({scale})">'+mark+txt(76,36,self.c['brand'],47,space=-2.2)+'</g>'

    def product(self, floor, t, video):
        if not self.demo:
            uri=self.detail if self.detail and video and t<3.96 else self.photo
            height=820 if video else 650
            return place(uri,64,floor-height,952,height)
        # Uniform camera move. Only the paper bag moves inside the bike.
        far=ease(t,3.55,4.52) if video else 1
        zoom=2.09-.095*ease(t,.1,2.1) if video else 1
        k=zoom*(1-far)+.977*far
        x=(537-810*k)*(1-far)+(540-500*k)*far
        y=floor+362*(1-far)-621*k
        progress=ease(t,1.93,2.49)
        shift=-64*(1-progress)+3*(ease(t,2.35,2.48)-ease(t,2.48,2.62))
        alpha=ease(t,1.90,2.12)
        bike=self.bike.replace('<g id="groceries">',f'<g id="groceries" opacity="{alpha:.3f}" transform="translate(0 {shift:.2f})">')
        shadow='<ellipse cx="500" cy="621" rx="480" ry="15" fill="#723d30" opacity=".21"/>'
        return f'<g transform="translate({x:.2f} {y:.2f}) scale({k:.5f})">'+shadow+bike+'</g>'

    def frame(self, t=6., *, video=False, zh=False):
        c=self.c
        h=1920 if video else 1350
        floor=1508 if video else 1157
        top=203 if video else 101
        base=432 if video else 275
        footer=1650 if video else 1272
        ink=self.ink
        def width(cap):
            return None if self.demo else cap
        intro=video and t<4
        stage=coast(floor,t) if self.demo else f'<rect width="1080" height="{h}" fill="{self.paper}"/>'
        stage+=self.product(floor,t,video)
        stage+=self.brand(73,top)
        if zh:
            stage+='<text x="1006" y="99" text-anchor="end" font-family="Noto Sans CJK SC, sans-serif" font-size="34" font-weight="700" fill="#113738">P1 城市电助力车</text>'
        else:
            stage+=txt(1006,top-2,c['model'],32,ink,align='end',space=2,width=width(535))
        if intro:
            first=t<2
            line=c['hook' if first else 'proof']
            local=t if first else t-2
            amount=1-ease(local,.06,.32)
            end=ease(local,1.78,1.99)
            stage+=f'<g opacity="{(1-amount*.78)*(1-end):.3f}" transform="translate(0 {28*amount-23*end:.1f})">'
            stage+=txt(67,base-8,line,142 if len(line)<12 else 119,ink,space=-5.4,width=width(932))+'</g>'
        elif zh:
            if not self.demo:
                raise ValueError('Chinese proof is part of the example only')
            stage+=('<g font-family="Noto Sans CJK SC, sans-serif" fill="#113738">'
                    '<text x="66" y="278" font-size="128" font-weight="700">买面包，</text>'
                    '<text x="67" y="426" font-size="134" font-weight="700">骑车去。</text></g>')
        else:
            step=ease(t,4,4.33) if video else 1
            two=ease(t,4.23,4.68) if video else 1
            stage+=f'<g opacity="{step:.3f}" transform="translate(0 {28*(1-step):.2f})">'
            stage+=txt(67,base,c['headline'],123 if len(c['headline'])<=15 else 103,ink,space=-6,width=width(936))+'</g>'
            stage+=f'<g opacity="{two:.3f}" transform="translate({-21*(1-two):.1f} 0)">'
            stage+=txt(66,base+141,c['accent'],176 if len(c['accent'])<11 else 121,ink,style='italic',space=-6,width=width(907))+'</g>'
        if not intro:
            opacity=ease(t,5.1,5.45) if video else 1
            stage+=f'<g opacity="{opacity:.3f}"><path stroke="{ink}" stroke-width="2.6" d="M76 {footer-76}H1004"/>'
            if zh:
                stage+=f'<text x="74" y="{footer}" fill="{ink}" font-family="Noto Sans CJK SC, sans-serif" font-size="48" font-weight="700">预约试骑</text>'
            else:
                stage+=txt(74,footer,c['cta'],54,ink,space=-1.9,width=width(776))
            stage+=f'<path fill="none" stroke="{ink}" stroke-width="6" d="M895 {footer-17}h103m-26 -26l26 26 -26 26"/></g>'
        if video and t>=7.72:
            # One lateral wipe. All typography leaves as a unit.
            pan=ease(t,7.72,8.17)
            card=f'<rect width="1080" height="1920" fill="{self.paper}"/>'
            card+=self.brand(80,788,2.15)+txt(83,902,c['model'],45,ink,space=3,width=width(912))
            card+=f'<path stroke="{self.tint}" stroke-width="12" d="M85 1018H{85+905*ease(t,8.09,8.55):.2f}"/>'
            card+=txt(79,1164,c['cta'],82,ink,space=-3,width=width(912))
            stage=f'<g transform="translate({-1080*pan:.1f} 0)">'+stage+f'</g><g transform="translate({1080*(1-pan):.1f} 0)">'+card+'</g>'
        return f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="1080" height="{h}" viewBox="0 0 1080 {h}">'+stage+'</svg>'

def run(args):
    subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y',*map(str,args)],check=True)


def render(doc, out, video, still_only):
    out.mkdir(exist_ok=True,parents=True)
    still=out/'poster-en.svg'
    still.write_text(doc.frame(),encoding='utf-8')
    if doc.demo:
        (out/'source-zh.svg').write_text(doc.frame(zh=True),encoding='utf-8')
    if still_only:
        return
    if not shutil.which('ffmpeg'):
        raise ValueError('SVG ready. PNG and MP4 require FFmpeg with librsvg and libx264.')
    for f in [still]+([out/'source-zh.svg'] if doc.demo else []):
        run(['-i',f,'-frames:v','1',f.with_suffix('.png')])
    if not video:
        return
    with tempfile.TemporaryDirectory() as tmp:
        tmp=Path(tmp)
        # Reuse an identical frame via a link when the underlying filesystem permits it.
        args=['-framerate',str(FPS),'-c:v','librsvg','-i',tmp/'%04d.svg']
        if doc.music:
            from score import write_wav
            write_wav(str(tmp/'score.wav'))
            args+=['-i',tmp/'score.wav','-c:a','aac','-b:a','192k']
        last=None
        for i in range(FPS*SECONDS):
            frame=doc.frame(i/FPS,video=True)
            file=tmp/f'{i:04d}.svg'
            if frame==last:
                try:
                    file.hardlink_to(prev)
                    continue
                except (OSError,AttributeError):
                    pass
            if shutil.disk_usage(tmp).free < len(frame.encode('utf-8'))+100_000_000:
                raise ValueError('Insufficient temporary storage. Reduce input file sizes or use another TMPDIR.')
            file.write_text(frame,encoding='utf-8')
            last,prev=frame,file
        run(args+['-threads','4','-c:v','libx264','-preset','veryfast','-crf','17','-pix_fmt','yuv420p',
                  '-movflags','+faststart',out/'motion.mp4'])


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('brief',type=Path,nargs='?',default=ASSETS/'bakery.json')
    parser.add_argument('--out',type=Path,required=True)
    flags=parser.add_mutually_exclusive_group()
    flags.add_argument('--video',action='store_true',help='Include the 10-second motion poster')
    flags.add_argument('--svg-only',action='store_true',help='No FFmpeg needed')
    a=parser.parse_args()
    try:
        if a.out.exists() and any(a.out.iterdir()):
            raise ValueError('Choose a new or empty output folder')
        render(Layout(a.brief),a.out,a.video,a.svg_only)
    except (OSError,ValueError,subprocess.CalledProcessError) as err:
        sys.exit(str(err))
    print('Rendered to',a.out,'— inspect typography, artwork and factual scope before publishing.')


if __name__=='__main__':
    main()
