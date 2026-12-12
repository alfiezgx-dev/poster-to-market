#!/usr/bin/env python3
"""Direct a 4:5 editorial photograph or a three-stage handoff as an SVG scene.

Input is an editor-reviewed JSON brief with prepared media. Exports stay local.
"""
import argparse
import json
import math
import shutil
import subprocess
import sys
import tempfile
import wave
from functools import lru_cache
from html import escape
from pathlib import Path
from PIL import ImageFont, Image
from poster import raster, colour, place, ease, run
from review import review

FPS=24
LENGTH=10
W,H=1080,1350


def group(s,x=0,y=0,k=1,a=0,op=1):
    if op<=0 or k<=0:
        return ''
    return f'<g transform="translate({x:.3f} {y:.3f}) rotate({a:.4f}) scale({k:.5f})" opacity="{min(op,1):.4f}">{s}</g>'


def rect(x,y,w,h,r,fill,op=1):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" opacity="{op:.4f}"/>'


def circle(x,y,r,fill,op=1):
    return f'<circle cx="{x}" cy="{y}" r="{r:.3f}" fill="{fill}" opacity="{op:.4f}"/>'


def star(x,y,r,c):
    return group(f'<path fill="{c}" d="M0 -1.3 Q.08 -.08 1 0 Q.08 .08 0 1.3 Q-.08 .08 -1 0 Q-.08 -.08 0 -1.3Z"/>',x,y,r)


def stroke(d,c,w,extra=''):
    return f'<path d="{d}" fill="none" stroke="{c}" stroke-linecap="round" stroke-linejoin="round" stroke-width="{w}" {extra}/>'


@lru_cache(None)
def font(face,weight,italic):
    if not shutil.which('fc-match'):
        raise ValueError('Install fontconfig to resolve and measure type.')
    style=('Bold ' if weight>=600 else '')+('Italic' if italic else '')
    family=face+(':style='+style.strip() if style else '')
    match=subprocess.check_output(['fc-match','-f','%{file}',family],text=True)
    ft=ImageFont.truetype(match,500)
    if face.casefold() not in ft.getname()[0].casefold():
        raise ValueError('Install '+face+' to preserve the type design.')
    return ft


@lru_cache(256)
def fit(s,sz,face,weight,it,track,limit):
    f=font(face,weight,it)
    em=f.getlength(s)/500 + (len(s)-1)*track
    size=min(sz,limit/max(.01,em))
    if size<.64*sz:
        raise ValueError('Reflow or shorten this line for the selected layout: '+s)
    return size


def type_at(s,x,y,sz,c,face='Inter',weight=700,it=False,track=-.036,align='start',limit=945):
    v=fit(s,sz,face,weight,it,track,limit)
    return (f'<text x="{x}" y="{y}" fill="{c}" font-family="{face}" font-size="{v:.3f}" '
            f'font-weight="{weight}" font-style="{"italic" if it else "normal"}" text-anchor="{align}" '
            f'letter-spacing="{track*v:.3f}">{escape(s)}</text>')


def anim(t,start,duration):
    a=min(1,max(0,(t-start)/duration))
    return 1-(1-a)**4


def sweep(t,start,end):
    return math.sin(ease(t,start,end)*math.pi)


def svg(scene):
    return ('<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
            'viewBox="0 0 1080 1350" width="1080" height="1350">'+scene+'</svg>')


def check_xy(pair):
    if not isinstance(pair,list) or len(pair)!=2 or not all(isinstance(u,(int,float)) and 0<=u<=m for u,m in zip(pair,(W,H))):
        raise ValueError('Give [x,y] on the 1080 by 1350 artboard')
    return pair


class Scene:
    def __init__(self,path):
        self.folder=path.parent.resolve()
        data=json.loads(path.read_text(encoding='utf-8-sig'))
        problems=review(data)
        if problems:
            raise ValueError('\n'.join(problems))
        self.c={r['id']:r['en'].strip() for r in data['copy']}
        self.art=a=data['art']
        if not isinstance(a,dict) or a.get('mode') not in ('editorial','handoff'):
            raise ValueError('Choose editorial or handoff')
        self.photo=a['mode']=='editorial'
        # These are semantic layouts. Do not infer approval or usage from category.
        if self.photo and not a.get('hero'):
            raise ValueError('Editorial requires a finished 4:5 hero photograph')
        if not self.photo and a.get('state')!='pending':
            raise ValueError('Handoff requires two completed steps and a pending final step. Set art.state to pending only if verified.')
        slots='brand kicker title line cta '+('open reply' if self.photo else 'doc first one second two pending name')
        if not self.photo and 'disclosure' in self.c:
            slots+=' disclosure'
        if not isinstance(a.get('static_cta',False),bool):
            raise ValueError('Set static_cta to true or false')
        if set(self.c)!=set(slots.split()):
            raise ValueError('Expected exactly these copy IDs: '+slots)
        if any(ord(ch)<32 for row in self.c.values() for ch in row):
            raise ValueError('Use single lines of copy')
        self.ink=colour(a['ink'])
        self.accent=colour(a['accent'])
        self.logo=raster(self.folder,a['logo'])
        if self.photo:
            self.end=colour(a['end'])
            self.hero=self.plate('hero')
            self.opener=self.plate('opener') if a.get('opener') else None
            self.origin=check_xy(a.get('origin',[540,675]))
            if a.get('atmosphere'):
                self.source=check_xy(a['source'])
                self.rise=int(a['rise'])
                if not 50<=self.rise<=850:
                    raise ValueError('Choose a plume height from 50 to 850 px')
            self.stars=[]
            for x,y,r in a.get('stars',[]):
                check_xy([x,y])
                if not 1<=r<=48:
                    raise ValueError('Check sparkle sizes')
                self.stars.append((x,y,r))
        else:
            self.paper=colour(a['paper'])
            self.base=colour(a['base'])

    def plate(self,key):
        name=self.art[key]
        uri=raster(self.folder,name)
        with Image.open(self.folder/name) as im:
            if abs(im.width/im.height-.8)>.002 or im.width<1080:
                raise ValueError('Supply a 4:5 photograph at least 1080 px wide. Recompose the crop first.')
        return f'<image width="1080" height="1350" preserveAspectRatio="xMidYMid slice" xlink:href="{uri}"/>'

    def layer(self,key,i):
        file=self.art.get(key)
        if not file:
            return ''
        p=file if file.lower().endswith('.png') else f'{file}/{i:04d}.png'
        asset=raster(self.folder,p)
        with Image.open(self.folder/p) as im:
            if key=='artwork' and im.size!=(W,H):
                raise ValueError('Supply 1080 × 1350 artwork with an alpha channel')
            if key=='atmosphere' and im.size!=(420,620):
                raise ValueError('Supply a 420 × 620 luminance matte')
        return asset

    def atmosphere(self,i):
        matte=self.layer('atmosphere',i)
        if not matte:
            return ''
        x,y=self.source
        h=self.rise
        w=round(h*420/620)
        area=(x-w/2,y-h,w,h)
        return ('<defs><mask id="air" maskUnits="userSpaceOnUse" x="0" y="0" width="1080" height="1350">'+
                place(matte,*area)+'</mask></defs><g mask="url(#air)">'+rect(*area,0,'#ffebdc',.49)+'</g>')

    def editorial(self,t,i,still):
        c,ink,warm=self.c,self.ink,self.accent
        x,y=self.origin
        def serif(s,xx,yy,sz,it=False,limit=920):
            return type_at(s,xx,yy,sz,ink,'Bodoni Moda',400,it,-.054,'middle',limit)
        def cap(s,xx,yy,col):
            return type_at(s,xx,yy,24,col,'Inter',700,False,.235,'middle',550)
        # Optical centre of the opening frame becomes the centre of an iris.
        curtain=ease(t,2.37,3.34)
        if not still and curtain<1:
            if self.opener is None:
                raise ValueError('Provide an opener for the editorial film')
            a=anim(t,.02,.73)
            b=anim(t,.49,.72)
            lead=self.opener
            lead+=group(serif(c['open'],x,y-9,96,False,374),0,28*(1-a),op=a)
            lead+=group(serif(c['reply'],x-3,y+81,118,True,348),0,23*(1-b),op=b)
            lead+=star(x-147,y-148,9*sweep(t,.02,1.7),ink)
            lead+=star(x+289,y+219,13*sweep(t,1.08,2.68),ink)
            lead+=star(x,y-129,15*ease(t,.65,1.42),warm)
            lead+=star(x,y+162,10*ease(t,.91,1.55),ink)
            if not curtain:
                return lead
        scene=self.hero+self.atmosphere(i)
        line1=anim(t,3.05,1.04)
        line2=anim(t,3.48,1.20)
        top=anim(t,4.32,1.1)
        scene+=group(serif(c['title'],432,246,194,False,744),0,(1-line1)*55,op=line1)
        scene+=group(serif(c['line'],611,443,219,True,749),(1-line2)*52,0,op=line2)
        scene+=group(cap(c['kicker'],540,78,ink),op=top)
        if still and self.art.get('static_cta'):
            scene+=type_at(c['cta'],1015,1290,40,ink,'Inter',700,limit=370,align='end')
        for j,(xx,yy,r) in enumerate(self.stars):
            size=r if still else r*ease(t,3.57+j*.22,4.78+j*.22)*(.83+.17*math.sin(t*2.14+j*2)+.46*sweep(t,4.9+j*.39,5.67+j*.39))
            scene+=star(xx,yy,size,ink if j%3 else warm)
        if not still and curtain<1:
            radius=1020*curtain
            return lead+f'<defs><clipPath id="iris">{circle(x,y,radius,"white")}</clipPath></defs>'+stroke(f'M{x} {y-radius}a{radius} {radius} 0 1 1 -.001 0',warm,2)+f'<g clip-path="url(#iris)">{scene}</g>'
        if not still and t>7.52:
            # One circular field, then the supplied mark and the invitation.
            if t>=8.36:
                scene=""
            r=1280*ease(t,7.52,8.36)
            scene+=circle(540,920,r,self.end)
            a=anim(t,7.99,.74)
            b=anim(t,8.31,.77)
            scene+=group(place(self.logo,187,518,706,180),0,41*(1-a),op=a)
            scene+=group(cap(c['cta'].upper(),540,811,'#40221b'),0,19*(1-b),op=b)
        return scene

    def ticket(self,t,j,still):
        c,ink,lime=self.c,self.ink,self.accent
        key=['first','second','pending'][j]
        who=['one','two','name'][j]
        final=j==2
        start=[.80,2.30,3.78][j]
        land=[1.7,3.2,4.8][j]
        p=anim(t,start,land-start)
        if not p:
            return ''
        stamped=ease(t,land-.14,land+.12)
        # Layered cast shadows and a white bevel give the three sheets thickness.
        h=305 if final else 235
        w=771 if final else 743
        layer=''
        for n in range(10,0,-1):
            layer+=rect(-w/2-n*2,6+n*2,w+n*4,h+7+1.5*n,27+n*2,'#120933',.032)
        layer+=rect(-w/2,7,w,h,28,'#98C15A' if final else '#ADA2DC')
        layer+=rect(-w/2,0,w,h,28,'url(#ticket'+str(j)+')')
        layer+=stroke(f'M{-w/2+2} 45V28Q{-w/2+2} 2 {-w/2+28} 2H{w/2-28}Q{w/2-2} 2 {w/2-2} 28V46','#ffffff',2.4,'opacity=".65"')
        if final:
            left=-w/2+42
            layer+=type_at(c[key].upper(),left,67,29,ink,'DM Mono',400,track=.04,limit=445)
            layer+=type_at(c[who],left-4,174,99,ink,track=-.057,limit=552)
            layer+=stroke('M-342 219H344',ink,1.7,'opacity=".67" stroke-dasharray="6 7"')
            layer+=type_at(c['doc'],left,272,29,ink,'DM Mono',400,track=.02,limit=300)
            # The horizontal dashes are an abstract routing motif, not a scannable code.
            for a in range(18):
                layer+=rect(100+13*a,247,4 if a%4 else 8,27,0,ink)
            layer+=circle(270,113,76,'#ffffff',.29)+circle(270,113,65,ink)
            # The latest step is pending. Never present it as approved.
            turn=0 if still else 180*ease(t,5.35,6.20)
            sand=stroke('M-23 -29H23M-23 29H23M-19 -28V-20C-19 -12 -6 -6 0 0C-6 6 -19 12 -19 20V28 M19 -28V-20C19 -12 6 -6 0 0C6 6 19 12 19 20V28',lime,5)
            sand+='<path fill="'+lime+'" d="M-12 21L0 10L12 21Z M-11 -17L0 -7L11 -17Z"/>'
            layer+=group(sand,270,113,1.03,turn)
        else:
            layer+=circle(-296,76,33,'#301364',.09)
            if stamped>0:
                layer+=group(circle(0,0,33,ink)+stroke('M-13 0L-4 9L14 -10','#FAF9FF',6),-296,76,stamped+.10*sweep(t,land,land+.28))
            layer+=type_at(c[key],-238,92,46,ink,track=-.046,limit=352)
            layer+=type_at(c[who],321,90,38,ink,'Inter',400,track=-.03,align='end',limit=188)
        # Counter-rotate the stack a little as the active slip lands.
        angle=[-9.5,-5.5,-2.0][j]
        v=0 if still else math.sin(2.55*t+j)*2
        future=sum(anim(t,z,.64) for z in [2.30,3.78][j:])
        dy=(2-j-future)*116
        return group(layer,[488,542,576][j]+(1-p)*755,[588,756,909][j]+dy+(1-p)*420+v,1,angle+(1-p)*24,op=p)

    def handoff(self,t,i,still):
        c=self.c
        lime,ink=self.accent,self.ink
        scene=f'<defs><linearGradient id="paper" x1="0" y1="0" x2="0.91" y2="1"><stop stop-color="{self.paper}"/><stop offset="1" stop-color="{self.base}"/></linearGradient>'
        for j,(u,v) in enumerate([('#E6E3FC','#B7B5E1'),('#FFFFFF','#ECE9FF'),('#E3FFAD',lime)]):
            scene+=f'<linearGradient id="ticket{j}" x1="0" y1="0" x2="0.8" y2="0.7"><stop stop-color="{u}"/><stop offset="1" stop-color="{v}"/></linearGradient>'
        scene+='</defs>'+rect(0,0,W,H,0,'url(#paper)')
        wire=self.layer('artwork',i)
        if wire:
            scene+=place(wire,0,0,W,H)
        else:
            scene+=stroke('M1110 430C690 330 700 650 1140 860S130 350 95 806S560 1005 375 1410','#FCFFFF',98,'opacity=".26"')
        scene+=place(self.logo,60,59,227,59)
        scene+=type_at(c['kicker'].upper(),1012,101,26,'#F7F7FF','DM Mono',400,track=.025,align='end',limit=555)
        for s,y,size,delay,colour_,room in [(c['title'],295,190,.0,'#ffffff',944),(c['line'],498,211,.22,lime,610)]:
            k=anim(t+.09,delay,.75)
            scene+=group(type_at(s,53,y,size,colour_,track=-.051,limit=room),-(1-k)*174,(1-k)*40,op=k)
        for j in range(3):
            scene+=self.ticket(t,j,still)
        if 'disclosure' in c:
            scene+=type_at(c['disclosure'].upper(),1014,1296,28,'#ffffff','DM Mono',400,track=.008,align='end',limit=500)
        if still and self.art.get('static_cta'):
            button=rect(-167,-46,334,92,46,'#FFFFFF')
            button+=type_at(c['cta'],-132,13,37,ink,limit=211)
            button+=stroke('M98 14L127 -15 M98 -15H127V14',ink,5)
            scene+=group(button,839,408)
        if not still and t>7.42:
            if t>=8.01:
                scene=""
            a=ease(t,7.42,8.01)
            b=anim(t,7.82,.76)
            d=anim(t,8.18,.77)
            scene+=group(rect(-840,-1050,1680,2100,90,ink),540,2000-1325*a,1,-9*(1-a))
            scene+=group(place(self.logo,200,505,680,164),0,95*(1-b),op=b)
            button=rect(-215,-57,430,114,57,lime)
            button+=type_at(c['cta'],-157,15,45,ink,limit=255)
            button+=stroke('M115 18L151 -18 M116 -18H151V17',ink,6)
            scene+=group(button,540,823,1,0,op=d)
        return scene

    def frame(self,i=150,still=False):
        draw=self.editorial if self.photo else self.handoff
        return svg(draw(i/FPS,i,still))


def score(doc):
    item=doc.art.get('score')
    if not item:
        return None
    f=(doc.folder/item).resolve()
    if not f.is_relative_to(doc.folder) or not f.is_file() or f.suffix.lower()!='.wav':
        raise ValueError('Use a local WAV file beside the brief')
    with wave.open(str(f),'rb') as w:
        if abs(w.getnframes()/w.getframerate()-LENGTH)>.005 or w.getnchannels() not in (1,2):
            raise ValueError('Use exactly ten seconds of mono or stereo PCM')
    return f


def render(doc,out,video):
    if out.exists() and any(out.iterdir()):
        raise ValueError('Choose a fresh directory.')
    audio=score(doc) if video else None
    poster=doc.frame(still=True)
    out.mkdir(exist_ok=True,parents=True)
    (out/'poster.svg').write_text(poster,encoding='utf-8')
    run(['-i',out/'poster.svg','-frames:v','1',out/'poster.png'])
    if not video:
        return
    with tempfile.TemporaryDirectory(dir=out) as td:
        tmp=Path(td)
        for i in range(FPS*LENGTH):
            frame=doc.frame(i)
            if shutil.disk_usage(tmp).free<len(frame)*4+100_000_000:
                raise ValueError('Insufficient disk space for intermediate frames.')
            (tmp/f'{i:04d}.svg').write_text(frame,encoding='utf-8')
        args=['-framerate',str(FPS),'-c:v','librsvg','-i',tmp/'%04d.svg']
        if audio:
            args+=['-i',audio,'-c:a','aac','-b:a','192k']
        run(args+['-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-threads','4','-c:v','libx264','-preset','fast','-crf','15','-movflags','+faststart',tmp/'film.mp4'])
        (tmp/'film.mp4').replace(out/'film.mp4')


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('brief',type=Path)
    ap.add_argument('--out',type=Path,required=True)
    ap.add_argument('--video',action='store_true')
    args=ap.parse_args()
    try:
        render(Scene(args.brief),args.out,args.video)
    except (OSError,ValueError,KeyError,TypeError,AttributeError,EOFError,subprocess.CalledProcessError,wave.Error) as e:
        sys.exit(f'Render stopped: {e}')
    print('Exported to',args.out,'— inspect the actual files before release.')
