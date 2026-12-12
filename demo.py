#!/usr/bin/env python3
"""Render a bundled 1080 × 1350 example locally. No downloads or font installation."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import wave
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent
SCRIPTS = ROOT / "skills" / "poster-to-market" / "scripts"
FONTS = ROOT / "site" / "fonts"
EXAMPLES = {"dusk": ("atmosphere", "mist"), "flow": ("artwork", "chrome")}


def check_tools(video, full):
    if sys.version_info < (3, 9):
        raise ValueError("Use Python 3.9 or newer.")
    tools = {"fc-match": "Fontconfig", "ffmpeg": "FFmpeg"}
    if full:
        tools["g++"] = "g++ with C++17 support (or try --lite)"
    for command, package in tools.items():
        if not shutil.which(command):
            raise ValueError(f"Missing {command}. Add {package} to PATH.")
    try:
        from PIL import ImageFont
        if not hasattr(ImageFont.FreeTypeFont, "getlength"):
            raise ImportError
    except ImportError:
        raise ValueError("Use Pillow 9.2 or newer with FreeType support.") from None
    if full:
        try:
            import numpy
            from scipy import ndimage, signal
            from scipy.io import wavfile
        except ImportError as exc:
            raise ValueError(f"Full video needs NumPy and SciPy ({exc}). Try --lite.") from exc

    encoders = ["png"]
    if video:
        encoders.append("libx264")
    if full:
        encoders.append("aac")
    for group, needed in (("decoders", ["librsvg"]), ("encoders", encoders)):
        listing = subprocess.check_output(["ffmpeg", "-hide_banner", "-" + group], text=True)
        available = {row.split()[1] for row in listing.splitlines() if len(row.split()) >= 2}
        for codec in needed:
            if codec not in available:
                raise ValueError(f"Use an FFmpeg build with {codec} in its {group}.")


def use_fonts(tmp, example):
    # Both fc-match (text measurement) and librsvg (rasterisation) read this file.
    conf = tmp / "fonts.conf"
    conf.write_text(
        f"<fontconfig><dir>{escape(str(FONTS))}</dir>"
        f"<cachedir>{escape(str(tmp))}</cachedir></fontconfig>", encoding="utf-8"
    )
    os.environ["FONTCONFIG_FILE"] = str(conf)
    faces = ["Inter_700Bold"]
    if example == "dusk":
        faces += ["BodoniModa_400Regular", "BodoniModa_400Regular_Italic"]
    else:
        faces += ["Inter_400Regular", "DMMono_400Regular"]
    for face in faces:
        if not (FONTS / (face + ".ttf")).is_file():
            raise ValueError(f"Restore site/fonts/{face}.ttf from the repository.")


def check_effect(example, tmp):
    """Check the actual compiler flags and libraries without drawing any frames."""
    _, effect = EXAMPLES[example]
    sources = ["music.py", effect + ".cpp"]
    if effect == "mist":
        sources.append("mist.py")
    for name in sources:
        if not (SCRIPTS / "effects" / name).is_file():
            raise ValueError(f"Restore scripts/effects/{name} or try --lite.")
    cmd = ["g++", "-std=c++17", "-march=native", SCRIPTS / "effects" / (effect + ".cpp")]
    cmd += ["-fopenmp", "-lz"] if effect == "chrome" else ["-fPIC", "-shared"]
    try:
        subprocess.run([*cmd, "-o", tmp / "probe"], check=True)
    except subprocess.CalledProcessError as exc:
        extra = ", OpenMP and zlib development files" if example == "flow" else ""
        raise ValueError(f"Check g++ with C++17{extra} or try --lite.") from exc


def build_video(example, brief, tmp):
    import direct
    import layers

    key, effect = EXAMPLES[example]
    data = json.loads(brief.read_text(encoding="utf-8-sig"))
    art = data["art"]
    # Copy only images that passed Scene validation. Never edit the sample brief.
    for field in ("logo", "hero", "opener") if example == "dusk" else ("logo",):
        target = tmp / (field + ".png")
        shutil.copyfile(brief.parent / art[field], target)
        art[field] = target.name
    print(f"Generating 240 {effect} frames and the {example} score…", flush=True)
    layers.build(effect, tmp / "effect")
    layers.build(example, tmp / "music")
    art[key] = "effect/frames"
    art["score"] = f"music/{example}.wav"
    staged = tmp / "brief.json"
    staged.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    return direct.Scene(staged)


def main():
    parser = argparse.ArgumentParser(description=__doc__, epilog="Example: python3 demo.py dusk --out my-proof")
    parser.add_argument("example", choices=EXAMPLES, nargs="?", help="omit with --check to test both examples")
    parser.add_argument("--out", type=Path, help="new or empty folder for poster.svg, poster.png and optional film.mp4")
    parser.add_argument("--video", action="store_true", help="also render a 10-second film with moving effects and music")
    parser.add_argument("--lite", action="store_true", help="render a silent film with the mist or chrome frozen at frame 150")
    parser.add_argument("--check", action="store_true", help="check dependencies and inputs for the selected mode without exporting")
    args = parser.parse_args()
    if not args.check and (not args.example or args.out is None):
        parser.error("choose dusk or flow and supply --out FOLDER")
    video = args.video or args.lite
    full = video and not args.lite
    if not args.check:
        out = args.out.expanduser().resolve()
        if out.exists() and (not out.is_dir() or any(out.iterdir())):
            raise ValueError(f"Choose a new or empty folder. No files changed in {out}.")
    check_tools(video, full)
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(SCRIPTS))
    import direct

    if args.lite:
        print("Lite video keeps the scene animation but uses a still effect and no music.", flush=True)
    for example in [args.example] if args.example else EXAMPLES:
        brief = ROOT / "examples" / example / "brief.json"
        with tempfile.TemporaryDirectory(prefix="poster-") as folder:
            tmp = Path(folder)
            use_fonts(tmp, example)
            scene = direct.Scene(brief)
            scene.frame(still=True)
            if video:
                for frame in (24, 222):
                    scene.frame(frame)
            if args.check:
                if full:
                    check_effect(example, tmp)
                print(f"{example} passed the dependency and input checks.")
                continue
            if full:
                scene = build_video(example, brief, tmp)
            print(f"Rendering {example}…", flush=True)
            direct.render(scene, out, video)
            print(f"Exported to {out}")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, ImportError, KeyError, TypeError, AttributeError,
            EOFError, wave.Error, subprocess.CalledProcessError) as error:
        sys.exit(f"Demo stopped: {error}")
