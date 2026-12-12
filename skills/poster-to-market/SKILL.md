---
name: poster-to-market
description: "Adapt Chinese product posters for English-speaking markets, design matching campaign visuals, animate product proof, or rebuild a still from an approved video. Use for 海报出海, 海报中译英, 产品海报本地化, 系列海报排版, 静态海报动态化, 视频转海报, overseas launch creative and poster QA. Covers cross-industry art direction, premium photography, workflow graphics, kinetic type, original sound, brand fidelity and export checks."
---

# Poster to Market

Build around one observable moment. A viewer who covers the headline should still be able to describe the product benefit. If the benefit is invisible, choose an honest demonstration, readable evidence or a labelled diagram.

Respond in the user's language. Deliver campaign copy in the target language. Make the actual requested assets when the materials and available tools allow. A plan alone is useful for a brief, a missing master or a request for direction.

## 1. Set the scope and freeze the master

- Choose **repair** for “只换文字 / 修乱码 / keep everything else”. Lock everything outside the edit, including faces, product, lighting, crop and negative space. Choose **adapt** to preserve a campaign system across languages, models and formats. Choose **concept** for an open redesign. A motion request can accompany any of these.
- Identify the intended viewer, market, channel, action and exact source version. Inspect the files and recent approvals first. Record a filename or version and video timecodes. User-designated final footage supersedes stale stills, even when the still has higher resolution. Use high-resolution originals only for matching elements. Raise conflicting claims instead of combining them.
- Make reversible assumptions explicit. For an unspecified English market use international English and preserve the original units. For an unspecified social concept start at 4:5 and add 9:16 only for requested motion. Treat these as design defaults. Ask only for gaps that affect truth, permissions or the requested output. A screenshot supports a draft. It may lack enough detail for a faithful final.
- Inventory the real mark, product master, people, copy, UI, disclosure, music and usage rights. Keep client files private. A request to create artwork does not authorise publishing it.

## 2. Edit the message

Read [the copy guide](references/localisation.md) for Chinese-to-English work, multiple audiences or disputed claims.

1. Transcribe all visible copy, including labels, screens, footnotes and small type. Mark uncertain readings. Separate approved numbers, scope and conditions from slogans.
2. Select one supported benefit and one matching piece of visual evidence. Draft a literal gloss for internal checking. Write a natural line for the situation a local viewer recognises. Put supporting detail where it can be read. Keep material qualifications with the claim.
3. Speak the line aloud. Inspect the actual line breaks. Avoid a noun stack that needs a paragraph to decode. Preserve names, model punctuation, capacities and approval scope. Give one preferred execution. Provide alternatives only when useful.
4. For claim-heavy work keep a source-to-copy ledger. Run the optional local check in [the production guide](references/renderer.md) if a structured brief is available. Resolve flagged issues, then verify meaning manually.

## 3. Choose the art direction, compose and inspect

For a concept or redesign, read [the art direction guide](references/art-direction.md). Select the scene by the evidence a viewer needs. Consider two compositions and use the strongest. Keep related product families consistent. For unrelated campaigns, change the image hierarchy, typography and motion according to the story. Do not default to the same centred product, split headline and bottom arrow. For a repair, stay within the approved master.

Read [the visual and motion guide](references/visual-motion.md) for layouts, series, repairs, motion and reverse adaptations.

- Decide what the viewer sees first, second and last. Reserve a quiet field for type. Keep the official mark and editable type independent of the clean image. Keep art-directed lettering in the supplied mark.
- For a series, use a measured reference card for visible letter height, alignment, tag padding, shared baseline, product scale and optical weight. Reflow English and resize the container before shrinking important text.
- Compare silhouettes, contact points, reflections, occlusion and shadows against the source. Never let a generated replacement stand in for an exact product. Preserve approved material outside the edit mask. Stop and label a draft when an exact repair needs a missing asset.
- Test at phone size, with the headline hidden and at full size. If the scene fails, fix the evidence before rewriting the slogan. Reopen the exported file for the last review.

## 4. Direct the movement when requested

Give each shot a time range, image, action or camera move, exact on-screen text and sound cue. Time the benefit to a visible change of state. Lock the product geometry. Animate separate layers or use real footage for the action. If only a flat image exists, use a crop, reveal or cut, and distinguish that treatment from a demonstrated feature.

Keep small type and marks out of generated footage. Composite them once. Check intermediate frames for collisions, verify the cut on mute and listen through the full exported soundtrack. If deriving a poster from video, select the frame with the clearest evidence, rebuild crisp type and check the wording against the designated cut.

## 5. Produce and hand off

- Use an appropriate editor or image workflow for the actual source. For prepared photographs or a three-stage decision, see [directed 4:5 production](references/directed-renderer.md). Use the editorial route for a sense of place and the handoff route for two completed steps with a pending decision. Optional layers supply procedural heat, a rendered chrome path or original scores.
- For an existing cut-out, a simple pack shot or the illustrative bicycle example, see [basic offline production](references/renderer.md). These are optional compositions. If the proof needs another form, build it with the right tools and reuse the independent copy review. Never force a repair into a template.
- In the skill directory, try `python3 -B scripts/poster.py --out bakery-demo --video` for the worked example. Use a new folder. For editable SVG only, replace `--video` with `--svg-only`.
- Return only relevant deliverables. For a campaign, provide English copy, editable art and final exports, plus a short account of the master, assumptions, checks performed and unresolved items. If requested, include a shot list, reproducible scene prompts and music cues. Keep production notes out of the public copy.
- Label unverified mock-ups, silent drafts and missing media honestly. Never claim to have watched, heard, tested or published something without doing so.
