# Poster to Market

[中文说明](README.zh-CN.md) · [Agent instructions](skills/poster-to-market/SKILL.md) · [Production guide](skills/poster-to-market/references/renderer.md)

**Cover the headline. Can you still see why the product matters?**

A skill for turning Chinese product creative into natural English posters and short motion ads. It connects the words, the visual evidence and the moment a feature becomes visible.

<p align="center">
  <img src="examples/source-zh.jpg" width="35%" alt="Chinese poster for a fictional orange city bike with a bag of bread inside its front basket">
  <img src="examples/poster-en.jpg" width="35%" alt="English adaptation with the line The bakery run, by bike.">
  <img src="examples/bakery.gif" width="24.6%" alt="Motion poster. Bread settles into the basket and the camera pulls back to reveal the bike.">
</p>

**买面包，骑车去。** becomes **The bakery run, by bike.** The line gives the rider a reason to go. The paper bag disappearing behind the basket rim shows how the bread gets home.

LOOPWICK is fictional. The example uses original vector artwork and a ten-second stereo score. The preview GIF is silent. Render the MP4 below to hear the paper rustle and the end-card cue.

## Give it a real brief

Attach an approved Chinese poster, the product master and the original mark. Try this with a skills-compatible agent.

> Use $poster-to-market to adapt this poster for UK commuters. Keep the product and logo unchanged. Show one everyday use in a 4:5 still and a ten-second vertical cut. Preserve every limit and qualifier. Give me the editable artwork, final files and a short list of anything you could not verify.

| When the brief says… | What the skill does |
| --- | --- |
| “Just replace the Chinese.” | Locks the rest of the design, flags ambiguous UI and inspects the exported repair. |
| “Make this a family of five.” | Compares actual cap heights, baselines, clear space and product scale across models. |
| “Make it move.” | Times the action, camera, legible type and continuous score against one clock. |
| “Use the final video.” | Selects proof from the approved cut and rebuilds the still without reviving old copy. |

## Install

With the skills CLI, run

```sh
npx skills add alfiezgx-dev/poster-to-market --skill poster-to-market
```

Alternatively, copy the complete [poster-to-market folder](skills/poster-to-market) into your agent's skills directory. The instructions and references work independently of the optional renderer.

## Reproduce the sample locally

From a checkout of this repository, use Python 3.9+ for the copy checks and SVGs. No model or API key is needed to reproduce the example.

```sh
S=skills/poster-to-market
python3 -B "$S/scripts/review.py" "$S/assets/bakery.json"
python3 -B "$S/scripts/poster.py" --out bakery-art --svg-only
```

For PNGs and a 1080 × 1920 MP4 with sound, use FFmpeg with librsvg, libx264 and AAC. Install Liberation Sans Bold, Liberation Serif Italic and Noto Sans CJK SC. Use an empty output folder each time.

```sh
python3 -B "$S/scripts/poster.py" --out bakery-film --video
python3 -B -m unittest discover -s tests
```

## Catch a consequential translation error

Copy [fleet.json](skills/poster-to-market/assets/fleet.json) into a private work folder. The source gives a **combined** limit of 3 kg across all hooks. Try writing “3 kg per hook.” and run the review command against your copy. It flags the missing qualifier and the unsupported wording. Try dropping the test conditions on the range claim, too.

The checker compares strings against the facts you supply. A human must still verify the source, translation, artwork and rights. The offline renderer accepts prepared PNG/JPEG assets and edited copy for one layout. It cannot extract text from a flat image or invent missing product footage. Use an appropriate editor for precise repairs.

[Copy guide](skills/poster-to-market/references/localisation.md) · [Art direction and motion](skills/poster-to-market/references/visual-motion.md) · [Use your own assets](skills/poster-to-market/references/renderer.md)
