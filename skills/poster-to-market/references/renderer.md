# Offline production guide

Run commands from the installed skill directory. Keep client briefs, assets and exports in a separate private folder. Use UTF-8. The agent or editor supplies the English and source mapping. These scripts do not use a model, contact a network, perform OCR or edit an existing flattened poster.

## Try the original example

```sh
python3 -B scripts/review.py assets/bakery.json
python3 -B scripts/poster.py --out bakery-demo --video
```

Python 3.9+ handles the checks and the example SVGs. For raster output use FFmpeg with the librsvg decoder. Video needs libx264 and optional AAC audio. Install Liberation Sans Bold, Liberation Serif Italic and Noto Sans CJK SC for consistent text. Check local support with `ffmpeg -decoders` and `ffmpeg -encoders`. Use a new output directory per version. If the renderer is unavailable, retain the editable SVG and identify the unrendered deliverables.

- `--svg-only` creates editable artwork. With neither flag, add PNG files at 1080 × 1350.
- `--video` also creates `motion.mp4`, 1080 × 1920, 30 fps, ten seconds. Allow temporary space for 300 SVG frames. Set TMPDIR to a large volume when needed.
- The example alone includes `source-zh.svg` and an illustrated scene. The Chinese design and motion are authored examples, tied to this one brief. The poster uses `poster-en.svg`. The English CTA is a fictional invitation.
- A public-facing draft should be checked in the intended editor. Different font substitutions can change spacing. Check the actual raster output, especially a long line or a large logo.

## Make a brief

Use [the example JSON](../assets/bakery.json) as a structural guide. Save a separate JSON file, e.g. `/work/launch/v2.json`. Replace every example fact, line and reference. Leave the packaged example unchanged.

| Field | Meaning |
| --- | --- |
| master, market, audience | Approved source version, target market and viewer, all non-empty strings |
| source_zh | Transcribed source including approved product names, numbers, conditions and actions |
| facts | Each has a unique id, a continuous source excerpt, allowed list and required list |
| allowed | Case-sensitive phrases that may cover digits. Keep component, quantity, unit and qualifier together. Use an empty list for no numbers. |
| required | Phrases required, ignoring case, on every line that cites that fact |
| ban | Words or phrases to flag, e.g. unapproved rankings. An empty list is valid. |
| copy | Each line has a unique id, master, en and non-empty list of facts IDs. Use one claim per row. |
| art | Needed only to render. See below. |

For a numerical example, map `双电池测试条件下，最高续航 80 公里` to an allowed phrase `Up to 80 km`, with required phrases `up to`, `in testing` and `with two batteries`. Then check the English “Up to 80 km in testing with two batteries.” Keep the whole qualified line together. This claim is too long for the example's headline slot. Use the independent review command and a suitable custom layout.

```sh
python3 -B scripts/review.py /work/launch/v2.json
```

Exit 0 means the supplied strings passed mechanical checks. Exit 1 indicates blockers. Exit 2 indicates a file, invocation or parsing problem. The check covers source links, versions, required strings, banned expressions, digits and residual Chinese in English text. It cannot verify truthful source mappings, meaning, permissions, embedded pixels or spoken words. A protected mark in Chinese belongs in the artwork and needs separate review. Check for an unintended claim even when there are no digits.

## Use supplied product images

For the optional product layout, install Pillow (`python3 -m pip install "Pillow>=9.2"`). Prepare a clean cut-out or a suitable photo, a real complete logo and optionally a detail photo. Use regular local PNG/JPEG files up to 4 MB each, below the brief folder. Orient them correctly before use. The layout preserves the aspect ratio and any existing background. A logo containing just an icon remains just an icon.

Replace the entire art object. Omit detail to use one image throughout. Omit score for silent video. Set score to `"@demo"` only when the included music fits. No other score is embedded automatically.

```json
{
  "mode": "product",
  "product": "hero.png",
  "logo": "wordmark.png",
  "detail": "detail.jpg",
  "paper": "#FFF4DB",
  "ink": "#113738",
  "accent": "#F74925"
}
```

The example renderer expects seven single-line IDs. Character ceilings are brand 12, model 22, headline 17, accent 14, cta 20, hook 16 and proof 16. Brand identifies the supplied mark. Model, headline, accent and cta appear on the still. Hook and proof appear in the opening shots. Additional rows are reviewed but never placed by this layout. Never place a mandatory qualifier in an unused row.

```sh
python3 -B scripts/poster.py /work/launch/v2.json --out /work/launch/proof-v2 --video
```

The custom clip introduces lines of type over the detail, cuts to the full product near four seconds and ends on the brand. It does not simulate product use. For real action, series repair, long copy, mandatory fine print, custom co-branding or other ratios use a dedicated composition and reuse the copy check separately.

For a second, copy-only exercise run `python3 -B scripts/review.py assets/fleet.json`. This fictional fleet brief is independent of the illustrated bicycle. In a separate copy, try changing the last line to “3 kg per hook.” or removing the battery condition. Both edits should trigger a block. Real limits must come from the approved product source.
