# Production guide · 制作指南

[English overview](README.md) · [中文说明](README.zh-CN.md)

## Choose a starting point

| Goal | Entry point |
| --- | --- |
| Edit the English on the two featured designs | Extract all files and open `site/index.html` in a desktop browser |
| Adapt your own Chinese brief with an agent | Install [the skill](skills/poster-to-market/SKILL.md) and supply artwork and factual constraints |
| Recreate the stills and films | Use `demo.py` from the repository root |
| Check text against a source ledger | Use [review.py](skills/poster-to-market/scripts/review.py) with your own JSON |
| Build from prepared assets | See [directed scenes](skills/poster-to-market/references/directed-renderer.md) and [simple product layouts](skills/poster-to-market/references/renderer.md) |

The editor is a local preview of two fixed layouts. It lets you edit three text lines, toggle the headline, reset and export. It checks the available width. It does not translate text, validate commercial claims, edit the underlying photography or generate a film. The public examples contain no customer data. Keep private briefs out of the project when sharing it.

解压后，在电脑浏览器里打开 `site/index.html` 即可试改两款海报的三行文字。浏览器预览仅检查可用字宽。要换产品图、重新翻译或导出带音乐的视频，请使用完整项目。不要把客户资料放进准备公开的项目目录。

## Build locally

The reference environment is Linux on a little-endian CPU with Python 3.12. Use Python 3.9 or newer. The copy check has no third-party dependencies. For PNG rendering, add Pillow, Fontconfig and FFmpeg with librsvg. The lightweight film also needs libx264. The complete films add AAC, NumPy, SciPy and g++ with C++17 support. Flowkin also uses OpenMP and zlib development headers.

The example below uses a Python virtual environment. On Debian or Ubuntu, typical system packages are `ffmpeg`, `fontconfig`, `g++`, `zlib1g-dev` and `python3-venv`. The installed FFmpeg build must include the required codecs. The preflight reports missing dependencies before starting a full render.

```sh
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 demo.py --check
python3 demo.py --check --video
```

系统工具需单独安装。只做静态图可以仅安装 Pillow，运行第一条检查命令。完整视频检查会编译项目附带的特效源码，确认当前环境支持所需工具。素材和配乐均可在本地处理，安装完依赖后无需联网。

| Command | Output |
| --- | --- |
| `python3 demo.py dusk --out build/dusk` | Coffee poster, editable SVG and PNG |
| `python3 demo.py flow --out build/flow` | Approval poster, editable SVG and PNG |
| `python3 demo.py dusk --lite --out build/draft` | Silent 10-second MP4 and stills, using a single steam frame |
| `python3 demo.py dusk --video --out build/dusk-film` | Stills, procedural steam, iris transition and original score |
| `python3 demo.py flow --video --out build/flow-film` | Stills, animated chrome path, staged slips and original score |

Use a new or empty output directory. Allow at least 2 GB of free space for a full build, including the system temporary directory. Both released MP4s run for 10 seconds at 24 fps, 1080 × 1350, with 48 kHz stereo audio. Encoder versions and font engines can affect output. The examples include the final films so you can inspect them without compiling anything.

每次导出使用空目录。建议至少留出 2 GB 空间，包括系统临时目录。两条成片都放在对应示例目录里，文件名是 `film.mp4`。如果只想看结果，直接播放即可。

## Adapt an example

1. Copy [Dusklet](examples/dusk/) or [Flowkin](examples/flow/) to a private folder. Replace the example brand, market, source and every fact and line. Keep the version field consistent.
2. Prepare artwork and set the paths in the `art` section. A full-bleed coffee scene needs a clear space for display type. The workflow illustration requires two completed steps and one pending decision. If that does not match the evidence, [select a different composition](skills/poster-to-market/references/art-direction.md).
3. Read the [field guide](skills/poster-to-market/references/directed-renderer.md) before rendering. The public briefs use one effect frame and omit audio. The demo command rebuilds their 240-frame effects and sound automatically. For a custom brief, supply your own sequence and WAV or generate layers with `layers.py`.
4. The custom renderer needs the fonts listed in the field guide visible to Fontconfig. The demo command handles them locally for the bundled examples. For a direct render, you can use the included [font files](site/fonts/) in your own local font setup.
5. Reopen the actual output. Check small text, product geometry, timing, conditions and the closing action. Review at phone width and at full resolution.

```sh
S=skills/poster-to-market
python3 "$S/scripts/review.py" /path/to/private/brief.json
python3 "$S/scripts/direct.py" /path/to/private/brief.json --out build/custom
```

为自己的项目改稿时，请复制一份简报到私人目录，逐项替换核准信息。已完成和待处理状态必须与原始依据一致。原图文字、使用权和重要限定词需要单独核对。画面不合适时，保留校对环节，按实际场景重做设计。

## Check a change

```sh
python3 -B -m unittest discover -s tests
python3 -B tools/build_preview.py
```

Run tests after installing the rendering dependencies to include the typography tests. Rebuild the browser preview only after editing the two public example briefs or source assets. The generator uses the local Fontconfig setup, so make the bundled font families available first. It writes both examples and font data to `site/artwork.js`. Never rebuild that public file with a client's artwork.

For a manual preview check, open both designs, edit the headline, paste an overlong line, reset, toggle the headline and save PNG and SVG. Open the saved files independently. Some editors substitute fonts or ignore embedded fonts. The preview should stay local and the artwork should remain readable at 360 px.

## Materials

Dusklet, Flowkin and LOOPWICK are fictional examples. The coffee plates are AI-generated concept images. The bicycle illustration, procedural effects and original scores are included as working examples. Fonts are supplied unchanged with their own notices for [Bodoni Moda](site/fonts/bodoni-moda-OFL.txt), [Inter](site/fonts/inter-OFL.txt) and [DM Mono](site/fonts/dm-mono-OFL.txt).
