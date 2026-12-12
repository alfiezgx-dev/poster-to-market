# Poster to Market

[中文说明](README.zh-CN.md) · [Download the project](https://github.com/alfiezgx-dev/poster-to-market/archive/refs/heads/main.zip) · [Agent skill](skills/poster-to-market/SKILL.md) · [Production notes](PRODUCTION.md)

Turn a Chinese product brief into an English poster and a ten-second film. **Hide the headline. Can you still see why the product matters?**

<p align="center">
  <a href="examples/dusk/film.mp4"><img width="48%" alt="Dusklet. Stay for coffee. A cup and a bag of decaf at blue hour." src="examples/dusk/poster.jpg"></a>
  <a href="examples/flow/film.mp4"><img width="48%" alt="Flowkin. Who signs next? Two completed steps and a pending signature." src="examples/flow/poster.jpg"></a>
</p>

<p align="center"><a href="examples/dusk/film.mp4">Watch Dusklet with sound</a> · <a href="examples/flow/film.mp4">Watch Flowkin with sound</a></p>

**Try it without installing anything.** [Download the ZIP](https://github.com/alfiezgx-dev/poster-to-market/archive/refs/heads/main.zip), extract it and open `site/index.html` in a desktop browser. Edit either headline, switch designs, or turn off the words and test the picture. Save a PNG or an editable SVG before closing the tab. The editor is a preview for these two designs. Check the downloaded type before use. It does not send your edits anywhere.

## Two briefs, two decisions

| Chinese brief | English line | What carries the idea |
| --- | --- | --- |
| 晚饭之后还想喝一杯？ | **Stay for coffee.** | The cup becomes a window onto the evening. The bag supplies the word “decaf”. |
| 查看下一步轮到谁签字。 | **Who signs next?** | The first two slips get ticks. The next signer gets an hourglass. Nothing suggests they have already signed. |

The agent skill helps choose a concept, adapt the language and check the final export. The local scripts render approved copy and prepared media. The [coffee brief](examples/dusk/brief.json) and [approval brief](examples/flow/brief.json) show exactly where each claim came from. All example brands and records are fictional. The coffee photography was generated with AI for this concept.

## Use your own brief

Attach the approved Chinese master, original mark and product assets to a compatible agent. Install with the skills CLI or copy the complete [skill folder](skills/poster-to-market/) into your agent's skills directory.

```sh
npx skills add alfiezgx-dev/poster-to-market --skill poster-to-market
```

> Use $poster-to-market to adapt this Chinese launch poster for UK buyers. Pick one benefit a viewer can see. Keep the product geometry, logo and all conditions intact. Deliver a 4:5 poster and a ten-second film, with editable type and a note on any unverified claims.

For a text-only repair, specify which elements must stay fixed. For an open brief, tell the agent who should act and why. The [art direction guide](skills/poster-to-market/references/art-direction.md) covers other stories, including mechanisms, comparisons, material details and events.

## Rebuild a campaign

With Python, Pillow, Fontconfig and FFmpeg with librsvg installed, run these commands from the project root. The demo uses the fonts included in this repository. It needs no API key.

```sh
python3 demo.py --check
python3 demo.py dusk --out build/coffee
python3 demo.py flow --out build/approval
```

Add `--video` for the moving effects and original music. Use `--lite` for a silent motion proof with static background effects. Use a fresh output folder for each run. See [setup, dependencies and custom media](PRODUCTION.md) for the full build.

## A mistake worth catching

The [fleet example](skills/poster-to-market/assets/fleet.json) limits **all hooks together** to 3 kg. “3 kg per hook” changes what the product promises. The review tool flags that wording and the loss of the combined limit. It also checks that test conditions stay with the range figure.

```sh
python3 skills/poster-to-market/scripts/review.py skills/poster-to-market/assets/fleet.json
```

The check works from the approved facts you enter. People still need to verify the translation, the source facts, any text embedded in images and the right to use the materials.

<details>
<summary>See the original bicycle example in Chinese, English and motion</summary>
<p align="center">
<img width="35%" src="examples/source-zh.jpg" alt="Chinese bakery run poster">
<img width="35%" src="examples/poster-en.jpg" alt="The bakery run, by bike.">
<img width="24.6%" src="examples/bakery.gif" alt="A bag settles behind the rim of the bicycle basket">
</p>

[How to reproduce the original illustration and vertical film](skills/poster-to-market/references/renderer.md)

</details>

## Share a hard case

If a headline breaks, a critical condition disappears or a layout fails in another industry, [open an issue](https://github.com/alfiezgx-dev/poster-to-market/issues) with a fictionalised source line, the intended audience and the result you expected. Please leave client files, private records and unpublished campaigns out of public issues.
