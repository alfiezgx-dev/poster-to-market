# Directed 4:5 scenes

Use only when the visual brief fits. These are two production routes and a set of reusable layer generators. The agent still needs to develop the concept, approve the copy mapping and prepare the right media. Use an editor or a bespoke scene for other geometry, timing or ratios.

## Shared brief and export

Use the same reviewed master, market, audience, source_zh, facts, ban and copy structure as the bakery JSON. Replace the example facts. Each copy ID must be unique. Include all required IDs for the chosen route. No extra copy rows are accepted because the renderer cannot guarantee visibility for a stray qualifier. Any claim needing a disclosure that cannot fit needs a different layout. The supplied mark represents the brand row. By default, the CTA appears on the closing shot, with the main poster left clean for the platform's own link. For a standalone poster requiring a visible invitation, set `art.static_cta` to true. Check the lower right of the editorial photo or the space to the right of the second handoff line for contrast and clearance. It must contain the brand if a wordmark is required. Inspect the mark yourself.

Use Python 3.9+, Pillow 9.2+, fontconfig, Inter Regular and Bold, FFmpeg with librsvg and, for video, libx264 and AAC. Use a fresh directory for every export. Keep each input file under the brief directory. Use PNG or JPEG up to 4 MB each, upright, with no more than 32 megapixels. Supply a ten-second mono or stereo PCM WAV for score. Omit score for a silent proof. Allow about 1 GB temporary storage for large plates.

From the skill directory run

```sh
python3 -B scripts/review.py /work/job/brief.json
python3 -B scripts/direct.py /work/job/brief.json --out /work/job/proof
python3 -B scripts/direct.py /work/job/brief.json --out /work/job/cut --video
```

The output has a self-contained SVG with editable type and linked-in image data and a 1080 × 1350 PNG. Video adds ten seconds at 24 fps as an MP4 at the same size. Fonts must be installed in the editor. Assets are embedded but fonts are not. For a 4:5 film prefer this script to stretching a vertical clip.

## Editorial

Use for two related photographic plates and a short invitation. Compose a clean full-bleed product hero with a calm upper 39 percent, the subject below that field and enough dark contrast for the selected ink. The first image in motion needs an empty central area for two short lines. Use 4:5 source art at least 1080 pixels wide. Install Bodoni Moda Regular and Italic. The staggered title is intentionally short.

Copy IDs are brand, kicker, title, line, open, reply and cta. The poster uses kicker, title and line. The opening shot adds open and reply. The end card carries the mark and cta. The opening iris is centred on origin. Place this on a visual feature, in artboard pixels. The title is centred on two different optical axes. Optional stars are [x,y,radius] and should never touch the type or change the product. The optional atmospheric layer is a 420 × 620 luminance matte. Its source is the bottom centre in artboard coordinates. Rise is its height in pixels. Omit atmosphere, source, rise and stars when the visual does not call for them.

Example art object for the fictional after-dinner concept

```json
{"mode":"editorial","hero":"table.png","opener":"overhead.png","logo":"mark.png","ink":"#FFF1C9","accent":"#FFB851","end":"#FFDC99","origin":[524,610],"atmosphere":"mist/frames","source":[329,960],"rise":375,"stars":[[188,348,16],[852,197,25]],"score":"music/dusk.wav"}
```

## Handoff

Use for two completed steps and a verified **pending** third step. An editorial interpretation of a workflow is not a product screenshot. Mark fictional records as such when presenting the design. Install DM Mono Regular. Choose a dark, saturated field, a light transparent brand mark, a dark ink for the text on the slips and a light accent for the next decision. A separate full-frame 1080 × 1350 RGBA artwork can pass behind the slips. Keep the header clear. Omit artwork for a basic path.

Copy IDs are brand, kicker, title, line, cta, doc, first, one, second, two, pending and name. Doc identifies the record. First and second are completed actions, one and two their actors. Pending describes the next action and name is the responsible person. Do not use this treatment if the status is uncertain. The clock on the last slip does not mean completed. The small dashes are decorative. An optional reviewed copy ID named disclosure, for example “Fictional example”, appears near the lower right of the handoff scene before the closing shot. Check that it fits. Use a bespoke design for longer disclosures or if they must persist throughout the film.

```json
{"mode":"handoff","state":"pending","logo":"mark.png","paper":"#4832EF","ink":"#180D40","accent":"#CBFF77","base":"#2810A1","artwork":"chrome/frames","score":"music/flow.wav"}
```

## Optional artwork and original sound

Both artwork and atmosphere accept a single PNG or a folder of 240 sequential PNGs, 0000.png to 0239.png. The still reads frame 0150. Bring your own sequence, omit the effect, or generate one locally. Use separate fresh output folders. Select the appropriate cue by mood and timing. Material for a mellow evening should rarely use a brisk sequence of review pings.

```sh
python3 -B scripts/layers.py mist --out /work/job/mist
python3 -B scripts/layers.py chrome --out /work/job/chrome
python3 -B scripts/layers.py dusk --out /work/job/music
python3 -B scripts/layers.py flow --out /work/second-job/music
```

Dusk and flow use NumPy and SciPy. Mist adds g++, C++17 and Pillow. Chrome needs g++, C++17, OpenMP and zlib development headers. The native effects target Linux on a little-endian CPU. Compile only the bundled source. For unsupported platforms provide external assets or leave effects out. Verify all colours, text bounds, camera composition and sound after rendering.
