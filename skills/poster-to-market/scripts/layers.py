"""Generate optional artwork or a ten-second original music cue into an empty directory."""
import argparse
from pathlib import Path
import subprocess
import sys
import tempfile


def build(kind, dest):
    root = Path(__file__).resolve().parent / 'effects'
    dest.mkdir(parents=True,exist_ok=True)
    if any(dest.iterdir()):
        raise ValueError('Choose a new or empty folder for each effect')
    def run(*args):
        subprocess.run(args,cwd=dest,check=True)
    if kind in ('dusk','flow'):
        run(sys.executable,'-B',root/'music.py',kind)
        return
    with tempfile.TemporaryDirectory(dir=dest) as tmp:
        tmp=Path(tmp).resolve()
        if kind=='chrome':
            (dest/'frames').mkdir()
            run('g++','-Ofast','-std=c++17','-march=native','-fopenmp',root/'chrome.cpp','-lz','-o',tmp/'draw')
            run(tmp/'draw','0','240','4')
        else:
            so=dest/'mist.so'
            try:
                run('g++','-O3','-std=c++17','-ffast-math','-march=native','-fPIC','-shared',root/'mist.cpp','-o',so)
                run(sys.executable,'-B',root/'mist.py')
            finally:
                if so.is_file():
                    so.unlink()
    if sum(1 for _ in (dest/'frames').glob('*.png'))!=240:
        raise ValueError('Incomplete sequence')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('kind',choices=['mist','chrome','dusk','flow'])
    p.add_argument('--out',required=True,type=Path)
    a=p.parse_args()
    try:
        build(a.kind,a.out.resolve())
    except (OSError,ValueError,subprocess.CalledProcessError) as exc:
        sys.exit(str(exc))
