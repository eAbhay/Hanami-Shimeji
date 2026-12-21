# Omen Chibi — character bible

Slug: `omen-chibi`. Second of two Omen-from-Valorant packs (the other is
`omen-cat`, published as a beta release 2026-12-21). This is a fan-work
pack: Omen and Valorant belong to Riot Games. Publishing needs per-pack
rights metadata (author, character/source, rights holder,
licence/permission basis, attribution, takedown path) per
`docs/SUBMISSIONS.md` — not created yet; Stage 1 builds core frames
locally only, pending owner approval.

`src/` is working material (reference sheets, pose sheets, sliced frames).
It is not published pack content and must not be bundled into a release ZIP.
Published content will be the final `shime1.png`–`shime46.png` set plus
`pack.json` metadata, once all frames pass the quality bar in `AGENTS.md`.

## Locked design

Humanoid chibi Omen. Explicitly **not** a cat — the sibling pack
`omen-cat` owns the cat design. No cat ears, no tail, no whiskers, no
wool ball, no paws.

- **Proportions:** classic chibi. Oversized head/hood about **55–60% of
  total height**, tiny torso, stubby arms and legs, big boots. Bipedal,
  upright. Silhouette must read at desktop-pet size: hood + face slits
  first, cape second, limbs third.
- **Face:** a pure-black void inside the hood. Exactly **three** vertical
  glowing cyan slits, evenly spaced, centre slit tallest — Omen's face.
  No eyes, no mouth, no nose, no skin, no blush, no expression marks.
- **Hood/cowl:** deep purple tattered hood framing the whole head, with a
  wrapped scarf/cowl around the neck and shoulders like Omen's outfit.
  Frayed hems, a few stitch/crack details. The hood never covers the
  face slits. No ears of any kind poking through it.
- **Outfit:** dark charcoal/navy armoured torso (segmented plates, one
  small glowing cyan chest accent), purple cape/cloak panels with
  tattered edges trailing behind to near the ground, dark belt, dark
  gloves (stubby mitten-like hands, no detailed fingers), dark boots.
  Subtle shadow-wisp accents at the cloak hem are allowed only if they
  chroma-key cleanly; drop them rather than fight fringe.
- **Palette siblingship:** same purple family as `omen-cat` so the two
  packs look like a pair on the catalogue.
- **Style:** clean anime cel shading, thin dark outlines, soft glow only
  on the three cyan slits and the small chest accent. No photorealism,
  no 3D render look, no text, no watermark, no weapons, no Valorant
  logos, no background scenery in frames.

## Palette

| Element | Colour |
| --- | --- |
| Face void | pure black `#000000`–`#050508` |
| Face slits / chest accent | glowing cyan `#35E0E6` core, pale cyan halo |
| Hood/cowl/cape | violet purple `#5B3A8E`–`#7A52B8`, deep shadow `#3D2766` |
| Armour/torso | charcoal navy `#2A2E3D`–`#3E4457`, plate highlights `#565E75` |
| Gloves/boots/belt | near-black `#1C1A24`–`#2E2A38` |
| Shadow wisps (optional) | desaturated violet `#4A3A6E`, kept solid for keying |

## Do / don't

Do:
- Keep exactly three cyan slits in every frame where the face is visible,
  including side profile (slits compress toward the front of the void but
  all three remain visible and countable).
- Face **left** in every frame (Hanami mirrors for right-facing movement),
  except front-facing sit/default poses (shime11, shime26) which face the
  viewer.
- Keep one shared 256×256 canvas, feet on a shared baseline, no individual
  trimming — padding is part of the anchor system (`docs/PACK-FORMAT.md`).
- Keep the whole character (hood top, cape hem, boot tips) inside the
  canvas with a small margin in every frame.
- Keep head size consistent across frames; identity drift shows first as
  head/body ratio changes.

Don't:
- No cat ears, tail, whiskers, paws, fur, or wool ball — that is
  `omen-cat`, not this pack.
- No mouth, nose, eyes, eyebrows, teeth, tongue, skin, or hair.
- No extra limbs, extra heads, detailed fingers, weapons (no rifle, no
  knife), no Valorant logos or text, no clothing beyond
  hood/cowl/armour/cape/gloves/boots.
- No background, floor shadow, or scenery baked into frames — transparent
  PNGs only. Source sheets use a flat solid green background for chroma
  keying.

## Canvas and anchors (256×256)

Per `docs/PACK-FORMAT.md`, scaled ×2 from the classic 128×128 anchors:

- floor/stand/walk/sit/sprawl: **128,256** (bottom centre) — boots/body
  base sit on the bottom edge of the canvas.
- ceiling hang/climb: classic **128,96** (hands grip the ceiling line);
  revisit with a custom `hanami-pet.json` anchor in Stage 2 if the
  dangling chibi would shrink too much, as `omen-cat` did.
- edge-sit/dangle: classic **128,224** (seat line, legs dangle below);
  custom seat row may be declared in Stage 2 if geometry needs it.
- pull-up frames: **192,256**.
- held/swing (shime5–10): grip point at the top of the hood/cape,
  grip-aligned near the canvas top, consistent across phases.

Standing chibi height target: about 200–220 px of the 256 canvas (hood
top to boot soles) — taller in-canvas than `omen-cat` because the biped
silhouette is narrower; width is not the limiting dimension. All frames
share one uniform scale from the pose-sheet cells rather than being
sized individually.

## 46-frame plan

Default Shimeji-ee numbering (see `docs/PACK-FORMAT.md`). Stage 1 covers
shime1–shime10 only; the rest wait for owner approval of the core frames.
Poses adapted to a biped chibi (arms/legs, not paws).

| Frame(s) | Pose | Notes for this character |
| --- | --- | --- |
| 1 | stand | Side profile facing left, stubby arms at sides, cape trailing right. |
| 2–3 | walk cycle | Two-step toddling walk facing left; arms swing opposite legs, cape sway. |
| 4 | fall | Body tilted, arms windmilling up, legs kicking, cape billowing up. |
| 5–6 | resist/struggle while held | Held by the hood/cape scruff, body twisting, stubby arms/legs flailing; two struggle phases. |
| 7–10 | swing while dragged | Hanging from hood/cape top, body pendulum-swinging through four phases, legs dangling. |
| 11 | sit | Front-facing sit, legs forward, cape pooled around. Default pose. |
| 12–14 | grab/climb wall | Facing left against wall, arms up gripping, legs scrambling; climb phases. |
| 15–17 | wall extras | 15 hold + look down; 16 wall slide, cape billowing up; 17 push-off leap away from wall. |
| 18–19 | bounce/land | Squashed landing on boots, cape flaring, then recover. |
| 20–21 | creep/sprawl/sleep | 20 low crouch-creep; 21 sprawled asleep on side, slits dimmed but still three, cape as blanket. |
| 22 | jump | Tucked leap facing left, arms up, cape streaming. |
| 23–25 | grab/climb ceiling | Both hands gripping overhead, body hanging straight down, legs kicking/sway phases; cape drapes toward floor. |
| 26 | sit and look up | Front sit, head tilted up. |
| 27–29 | sit/idle extras | 27 sit arms-crossed grumpy; 28 sit leg-swing; 29 front sit arm-wave (Hanami `wave`). |
| 30–33 | sit on edge / dangle | Sit on top of an invisible window edge facing left (side profile, as owner preferred for `omen-cat`), legs dangling over the edge, cape behind; subtle phases (look down, leg swing, arm lift, settle). No drawn ledge. |
| 34–35 | carry | Trot carrying a small tied parcel overhead; parcel slipping. |
| 36–37 | pull-up | Hang from ledge at upper right (anchor 192,256); climb-reach over ledge. |
| 38–39 | split / roll | Flat face-down splat, cape puddled; on back, arms/legs curled up. |
| 40–43 | stretch/shake/run | Big arm stretch; shake with fluffed cape; run crouch; run stride (Hanami `run` candidate). |
| 44–46 | idle/sleep/wake | Head-tilt stand; curled sleep under cape (Hanami `sleep`); wake stretch stand. |

## Status

- [x] Character bible (this file)
- [x] Master reference sheet (`src/master-reference.png`) — front stand,
  side stand facing left, front sit
- [x] Core frames shime1–shime10 (`src/frames/`, sliced from pose sheet
  by `src/process_frames.py`)
- [x] Contact sheet (`preview-contact-sheet.png`) + visual QA
- [x] Owner approval of Stage 1 (2026-12-21), including the lighter
  lavender hood — do not deepen/recolour; match Stage 1 palette exactly
- [x] Stage 2 frames shime11–shime46 (four pose-group sheets,
  `src/process_frames_{11_19,20_28,29_37,38_46}.py`)
- [x] Full contact sheet, preview GIF/PNG, `dist/Omen-Chibi.zip` with
  custom-anchor `hanami-pet.json` (`src/build_pack.py`), validation
- [ ] Owner approval to publish (pack.json/catalogue/release not created)

Stage 1 QA notes (2026-12-21): identity holds across master sheet and all
10 frames — exactly three cyan slits in every frame, no cat ears/tail/
whiskers/wool ball, no extra limbs, no cropped cape, zero green-fringe
pixels after key + despill (swing frames despilled again after pendulum
rotation). Held/swing frames show the hood gathered into a scruff knot at
the grip point, mirroring omen-cat's cape-knot grip. Swing phases 7–10
were height-normalised after rotation (generated phases varied in aspect;
shime10 was ~10% shorter) and given code pendulum rotation
(-8°/-3°/+3°/+8°). Known quirks: hood purple reads lighter lavender than
omen-cat's deeper violet (consistent within this pack; siblings, not
twins); walk phases 2/3 differ mainly in legs, arm swing subtle; fall
frame 4 face tilts down so slits read diagonal; chest cyan accent is
only visible in some poses (side profile hides it). Outfit reference
`src/omen-outfit-reference.jpg` is third-party promotional art used only
as a generation reference — never publish it.
`tools/validate_pack.py` passes the 10-frame set (256×256, frames 1–10)
with the expected "not a full 46-frame pack" warning;
`tools/validate_catalog.py` passes (1 pack, omen-cat).

Stage 2 QA notes (2026-12-21): all 46 frames transparent 256×256;
`tools/validate_pack.py --full` passes (climb/ceiling/sit/sleep, custom
mapping warning expected); `tools/validate_catalog.py` passes (1 pack,
omen-cat — chibi not catalogued yet). ZIP `dist/Omen-Chibi.zip`
2,152,769 bytes, sha256
`6cabf614806424b8a5a7b3699f14a523361fcce651cd1004bda17d507da8531c`,
layout `img/Omen Chibi/shime1..46.png` + `hanami-pet.json` (wall grip
x=24, ceiling grip 128,8, windowsill seat 128,155, sleep=45, wave=29,
fidgets 40/41/42/46, explicit jump/sitDangle). Ceiling 23–25 are
both-hands overhead grip with hanging body and leg-swing phases (25
mirrored in processing so phases swing opposite). Windowsill 30–33 are
side-profile edge sits, hood tops identical at y=6, bbox bottoms
250/252/249/249 — no vertical jump between phases; seat anchor 155.
Green fringe: 0 measured in frames 11–46; 13 fringe pixels total remain
across Stage 1 frames 1–6 at a strict threshold. Known quirks: sit 11
is 176px and sit-look-up 26 is 172px (slightly small vs standing 209);
21 reads as compact curled sleep rather than stretched sprawl; 34/40/46
show one arm in side profile (far arm hidden); 38 face-down splat hides
the slits (ground contact); 39 reads slightly front-sit-like; 42 is
edge-to-edge wide with ~1px wispy cape tip clipped per side; 16 wall
slide cape tip at y=1; 36 pull-up is narrow side profile with slight
leg kick; 37 faces right toward the ledge (omen-cat convention).
Awaiting owner approval to publish.
