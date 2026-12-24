# Omen Cat — character bible

Slug: `omen-cat`. First of two Omen-from-Valorant packs (the other is
`omen-chibi`). This is a fan-work pack: Omen and Valorant belong to Riot
Games. Publishing needs per-pack rights metadata (author, character/source,
rights holder, licence/permission basis, attribution, takedown path) per
`docs/SUBMISSIONS.md` — that metadata is in `pack.json` (fan-work-policy basis).

`src/` is working material (reference sheets, pose sheets, sliced frames).
It is not published pack content and must not be bundled into a release ZIP.
Published content will be the final `shime1.png`–`shime46.png` set plus
`pack.json` metadata, once all frames pass the quality bar in `AGENTS.md`.

## Locked design

Identity reference: razor's avatar design — a sitting anime black cat wearing
Omen's tattered purple hood, scarf and cape.

- **Species/build:** small anime black cat, quadruped. Chibi proportions:
  oversized head/hood (about 45% of sitting height), short legs, round body.
  Never bipedal, never human hands — paws only.
- **Face:** a pure-black void inside the hood. Exactly **three** vertical
  glowing cyan slits, evenly spaced, centre slit tallest — Omen's face.
  No eyes, no mouth, no nose, no muzzle, no teeth, no blush. Thin pale
  whiskers (2–3 per side) may emerge from the void's lower sides.
- **Ears:** two pointed black cat ears poking **through** the hood, dark
  mauve inner ear. Ears are always visible in front and side views unless a
  pose explicitly flattens them (resist/fall may flatten, never remove).
- **Hood/scarf/cape:** tattered purple hood framing the face void, wrapped
  purple scarf around the neck, tattered purple cape/cloak trailing behind
  the body to near the ground. Frayed hems, a few stitch/crack details.
  The cape never covers the face slits and never hides all four legs in
  standing/walking poses.
- **Fur:** near-black charcoal, slightly lighter than the face void so the
  body reads against the face. Subtle fur tufts at chest, cheeks and tail.
- **Tail:** one long fluffy black tail, visible in every pose, trailing or
  curling behind/beside the body. Never two tails, never cropped by the
  canvas edge.
- **Wool ball:** a ball of dusty lavender yarn with a loose strand, present
  **only** in the default/sitting poses (master reference, shime11 sit,
  shime26 sit-look-up, edge-sit if it reads well). It never appears in
  stand/walk/fall/resist/swing/climb/ceiling frames — the cat does not carry
  it around.
- **Style:** clean anime cel shading, thin dark outlines, soft glow only on
  the three cyan slits. No photorealism, no 3D render look, no text, no
  watermark, no background scenery in frames.

## Palette

| Element | Colour |
| --- | --- |
| Face void | pure black `#000000`–`#050508` |
| Face slits | glowing cyan `#35E0E6` core, pale cyan halo |
| Fur | charcoal black `#23202B`–`#35313F`, lighter chest tuft |
| Inner ear | dark mauve `#4A3542` |
| Hood/scarf/cape | violet purple `#5B3A8E`–`#7A52B8`, deep shadow `#3D2766` |
| Wool ball | dusty lavender `#9B8EC4` with darker strand lines |
| Whiskers | pale grey `#CFCBD8`, thin |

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
- Keep the whole cat (ears, cape hem, tail tip) inside the canvas with a
  small margin in every frame.

Don't:
- No mouth, nose, eyes, eyebrows, teeth, tongue, or expression marks.
- No extra limbs, extra tails, extra ears, human hands, fingers, or clothing
  beyond hood/scarf/cape. No weapons, no Valorant logos or text.
- No wool ball outside default/sitting poses.
- No background, floor shadow, or scenery baked into frames — transparent
  PNGs only. Source sheets use a flat solid background for chroma keying.

## Canvas and anchors (256×256)

Per `docs/PACK-FORMAT.md`, scaled ×2 from the classic 128×128 anchors:

- floor/stand/walk/sit/sprawl: **128,256** (bottom centre) — paws/body base
  sit on the bottom edge of the canvas.
- ceiling hang/climb: classic **128,96**, but this pack uses a custom
  **128,8** grip anchor declared in `hanami-pet.json` (see Stage 2 notes).
- edge-sit/windowsill: classic **128,224**, but this pack declares a custom
  seat row **128,188** in `hanami-pet.json` (see fix notes below).
- pull-up frames: **192,256** (shime37 is x-clamped to centre 170 to stay
  on canvas at uniform scale).

Standing/walking cat height: about 165–175 px of the 256 canvas (ears to
paws). The streaming cape + tail make the silhouette wide, so width is the
limiting dimension; all frames share one uniform scale (0.47 from the
512-px pose-sheet cells) rather than being sized individually.

## 46-frame plan

Default Shimeji-ee numbering (see `docs/PACK-FORMAT.md`). Stage 1 covers
shime1–shime10 only; the rest wait for owner approval of the core frames.

| Frame(s) | Pose | Notes for this character |
| --- | --- | --- |
| 1 | stand | Side profile facing left, four paws down, cape trailing right, tail low. No wool ball. |
| 2–3 | walk cycle | Two-step cycle facing left; legs alternate, body bob minimal, cape/tail sway. |
| 4 | fall | Body stretched, legs splayed down/out, cape billowing up, ears flattened. |
| 5–6 | resist/struggle while held | Held by the scruff/cape, body twisted, paws paddling, ears flat; two struggle phases. |
| 7–10 | swing while dragged | Hanging from scruff/cape top, body pendulum-swinging through four phases (left, centre-left, centre-right, right), legs dangling. |
| 11 | sit | Front-facing sit with wool ball between front paws (default pose). |
| 12–14 | grab/climb wall | Facing left against wall, front paws up gripping, climb phases; cape hangs down. |
| 15–17 | wall extras | 15 hold + look down; 16 wall slide, cape billowing up; 17 push-off leap away from wall. |
| 18–19 | bounce/land | Squashed landing, cape flaring, then recover. |
| 20–21 | creep/sprawl/sleep | 20 low creep; 21 sprawled asleep on side/belly, slits dimmed but still three, tail curled. |
| 22 | jump | Arched leap facing left, legs tucked/extended, cape streaming. |
| 23–25 | grab/climb ceiling | Both front paws gripping overhead (custom anchor 128,8), body hanging straight down, hind legs/tail sway phases; cape drapes toward floor. |
| 26 | sit and look up | Front sit, head tilted up, wool ball present. |
| 27–29 | sit/idle extras | 27 groom paw; 28 sit tail-flick; 29 front sit paw-wave (Hanami `wave`). |
| 30–33 | sit on edge / windowsill | Side-profile sit facing left on top of an invisible window edge; haunches + front paws on the seat line (custom anchor 128,188), tail hanging down over the edge; subtle phases (look down, tail sway, paw lift, settle). No wool ball, no drawn ledge. |
| 34–35 | carry | Trot balancing a small tied parcel on the back; parcel slipping off. |
| 36–37 | pull-up | Hang from ledge at upper right (anchor 192,256); climb-reach over ledge. |
| 38–39 | split / roll | Flat front splat, cape puddled; on back, paws curled up. |
| 40–43 | stretch/shake/pounce | Cat stretch; shake with fluffed cape; pounce crouch; pounce leap. |
| 44–46 | idle/sleep/wake | Curious head-tilt sit; curled sleep (Hanami `sleep`); wake stretch stand. |

## Stage 1 status

- [x] Character bible (this file)
- [x] Master reference sheet (`src/master-reference.png`) — front sit with
  wool ball, side stand facing left, side sit with wool ball
- [x] Core frames shime1–shime10 (`src/frames/`, sliced from
  `src/pose-sheet-shime1-10.webp` by `src/process_frames.py`)
- [x] Contact sheet (`preview-contact-sheet.png`) + visual QA
- [x] Owner approval before frames 11–46 (approved 2026-12-21, cape-knot grip accepted)

Stage 1 QA notes (2026-12-21): identity holds across all 10 frames — exactly
three cyan slits in every frame (zoom-checked), ears through the hood, no
extra limbs/tails, no cropped cape or tail, no visible green fringe after
chroma-key + despill. Known imperfections: in shime5 the ears are flattened
under the hood (reads as struggling, but ears are barely visible); held
frames (5–10) show the cape gathered into a knot at the grip point, which
reads as being held by the cape; stand/walk capes stream horizontally
rather than draping as in the master sheet; walk phases 2/3 differ subtly.
Swing frames 7–10 were given a small code rotation around the grip point
(-10°/-3.5°/+3.5°/+10°) so the phases form one pendulum arc.
`tools/validate_pack.py` passes the 10-frame set (256×256, frames 1–10)
with the expected "not a full 46-frame pack" warning.

## Stage 2 status (2026-12-21)

- [x] Frames shime11–shime46 generated in 3×3 pose-group sheets
  (`src/pose-sheet-shime11-19.png`, `-20-28`, `-29-37`, `-38-46`, plus fix
  sheets for 19/26 and 33/36/37/45), processed by
  `src/process_frames_stage2_a.py` / `_b.py` at uniform scale 0.47
- [x] Per-group contact sheets + full 46-frame sheet
  (`preview-contact-sheet-full.png`) + visual QA
- [x] Animated preview (`preview.gif`: walk cycle, sit/wool-ball, wave)
- [x] Local ZIP `dist/Omen-Cat.zip` (`img/Omen Cat/shime1..46.png` +
  `hanami-pet.json`), built by `src/build_pack.py`;
  `tools/validate_pack.py --full` passes (46 frames, 256×256,
  capabilities climb/ceiling/sit/sleep)
- [ ] Push to GitHub / GitHub Release / catalogue `pack.json` — not done;
  download hosting is not live yet

Anchor deviations (declared in the ZIP's `hanami-pet.json`, image pixels):
ceiling frames 23–25 are fully-stretched dangling cats (~600px in-sheet);
at the classic grip anchor y=96 they would shrink to ~57% size, so they use
grip anchor (128,8) at scale ~0.41–0.43 (~87–91% size). Edge-sit frames
30–33 were originally front-facing dangles with seat rows ~173/173/185/159;
see the 2026-12-21 fix below for the current windowsill pose and seat row 188. Wall frames 12–16 grip at the
left edge, so wall anchor x=24 instead of 128. `hanami-pet.json` also maps
`sleep`=45 (curled), `wave`=29, fidgets=40/41/42/46, and defines
jump/sitDangle explicitly (Hanami falls back to fall/sit for those when a
pack maps anything). Other Shimeji-ee apps ignoring `hanami-pet.json` will
place ceiling/edge-sit/wall frames with classic anchors — offset, not broken.

Stage 2 QA notes: exactly three cyan slits in every frame, ears through
hood, one tail, no extra limbs, no cropped cape/tail, zero green-fringe
pixels, wool ball only in shime11/26. Remaining weak frames: 12–15 wall
climb phases are very similar (far legs merged, subtle cycle); 16 cape tip
touches canvas top; 18 reads as flat sprawl more than bounce-squash; 19
hindquarters still sit-like; 21/45 sleep slits full brightness, not dimmed
(45 also diagonal); 22 jump feet only ~26px above canvas bottom; 26 look-up subtle; 27
groom paw partly covers face void; 35 glance back at
parcel not readable; 36 hind legs trail instead of kicking; 37 reads as
climb-reach, chest not yet over ledge; 41 shake cape flame-like, one ear
partly lost in fluff; 46 similar to 40 stretch.

## Frame fix (2026-12-21, owner feedback)

Abhay found ceiling frames 24/25 weird (one-arm sideways / diagonal hang,
inconsistent with 23) and the front-facing edge-sit dangle weird on top of
a window. Replaced via `src/pose-fix-shime24-25.webp` and
`src/pose-fix-shime30-33.webp`, processed by `src/process_frames_fix2.py`;
old frames backed up in `src/frames-v1/`:

- **24/25 ceiling:** both front paws gripping overhead at anchor (128,8),
  body hanging straight down like 23, cape draping toward the floor;
  24 hind legs apart/swung right with tail curling right, 25 legs
  together/swung left with tail curling left. Scale ~0.54 to fill
  grip-to-bottom like 23.
- **30–33 windowsill sit:** side profile facing left, haunches and front
  paws on the seat line, head looking down over the edge, cape down the
  back, tail hanging below the seat line and curling. Phases: 30 look
  down, 31 head tilt/tail sway, 32 one front paw lifted, 33 settled.
  Uniform scale 0.47; custom seat anchor (128,188) for all four phases in
  `hanami-pet.json` (`sitDangle`). No drawn ledge, no wool ball.

ZIP rebuilt and `validate_pack.py --full` passes. Remaining quirks: 24/25
heads read slightly larger than 23's; 32's seated base sits a few px higher
than 30/31/33 (paw-lift phase); windowsill cats are a touch smaller than
the front sit (11/26). Excerpt sheet: `preview-fix-24-25-30-33.png`
(red lines = grip/seat anchors, QA only, not in frames).

## Published v1.0.0 (2026-12-21)

Abhay approved the fixed frames; shime32 shifted up 6px to align with
30/31/33 (its `sitDangle` anchor compensated to 128,182). Pack published
as GitHub Release `omen-cat-v1.0.0` with `Omen-Cat.zip` (1,900,633 bytes,
sha256 e2665ace922d9ee4bf45631a6b5287b2d9ff4e7898c804f78d5385e65e6f44e0)
plus preview assets; catalogue entry in `pack.json` / `data/catalog.json`.

## v1.0.1 fix (2026-12-22, owner feedback)

- **Swing direction:** shime8/shime10 redrawn (`src/pose-fix-shime8-10.webp`,
  processed by `src/process_frames_v101.py`) so the body hangs to the
  **right** of the cape knot, shime10 swung further than shime8, cat still
  facing left. shime7/shime9 (body hangs left) re-extracted from the
  Stage 1 sheet. Tilt order fixed for Hanami's swing `[9,7,1,8,10]`:
  far ends 9/10 get the biggest tilt, 7/8 the smaller — code rotations
  7:−3.5°, 9:−10°, 8:+3.5°, 10:+10° (PIL counter-clockwise positive;
  8/10 also lean right in the redrawn art). The old −10/−3.5/+3.5/+10
  sequence treated 7→10 as one arc and made left/right swing read the same.
- **Grip point:** cape knot at (128,16) in every held frame 5–10
  (measured topmost-knot x 127.5–129 after processing; shime9's ear tip
  sits slightly higher at x≈111). Previously the knot sat at x≈90–104.
- **Size 40%:** all frame content scaled to 40% within the 256 canvas,
  each frame shrunk toward its own anchor (floor 128,256; grip 128,16;
  ceiling 128,8; wall 24,256; windowsill seat 128,188/182; pull-up
  192/170,256), so `hanami-pet.json` anchors are unchanged. Note Hanami
  normalises on-screen size by stand-frame visible height
  (`PetSize.cs`, target 100 px), so in-canvas shrink alone does not
  change Hanami display size; `hanami-pet.json` now also declares
  `"scale": 0.4` and explicit `"swing": [9,7,1,8,10]` for when Hanami
  reads a pack scale factor. Standing cat is now ~67 px tall in-canvas
  (was ~167 px).
- Old frames backed up in `src/frames-v1.0.0/`. ZIP rebuilt:
  462,803 bytes, sha256
  a23807d988f9a99958a43759beb4b9da751867f7fd803a730dafc74db169e726,
  `validate_pack.py --full` passes. pack.json bumped to 1.0.1 with
  `omen-cat-v1.0.1` release URLs.

## v1.0.3 walk-phase fix (2026-12-23)

shime2/shime3 regenerated as a matched pair (`src/pose-fix-walk-shime2-3.webp`,
processed by `src/process_frames_walkfix2.py`; old frames backed up as
`src/frames/shime{2,3}-pre-walkfix2.png`). Opposite diagonal trot phases:
shime2 front-near + back-far forward, front-far + back-near back (cape
lifted/streaming high, tail raised); shime3 opposite diagonal (cape low
sweeping, tail low). Far legs lighter blue-grey so the diagonal reads at
thumbnail size. Same visible height as shime1 (167px), centre-x 128,
baseline y=256, scale 0.4 kept. ZIP 1,879,644 bytes, sha256
82b5379f44ae73a9ad476c709ba4ca95ccb716a1770528a531119218ea22b5de,
`validate_pack.py --full` passes.
