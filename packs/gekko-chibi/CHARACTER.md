# Gekko Chibi — character bible

Slug: `gekko-chibi`. Sixth pack from the owner-confirmed queue
(`docs/PACK-QUEUE.md`, 2026-12-22), built full-pipeline with no stage
gates by the queue worker. Fan-work pack: Gekko, Wingman and Valorant
belong to Riot Games; `pack.json` carries author/character/rights/
licence/attribution metadata. Awaiting owner final approval in the
Shimeji Pack Queue space before publishing.

`src/gekko-outfit-reference.webp` is third-party promotional art used
only as a generation reference — **never publish it** (exclude from
bundles). `src/` is working material, not release content.

## Locked design

Humanoid chibi Gekko with Wingman in every frame, Dizzy/Mosh cameos. No cat ears/tail/whiskers/
paws, no gun.

- Proportions: oversized head ~55% of height, tiny body, stubby limbs.
- Hair: bright lime-green swept-up top with shaved sides.
- Face: warm brown skin, cheerful grin, small arm tattoos, purple ear
  stud; expressions allowed (grumpy 5–10/27, spiral dizzy eyes
  18/19/38/39, yawn 40/46, closed-eye sleep 21/45).
- Outfit (per official art): sleeveless green knit vest with round
  green creature-pouch device over a purple graphic tee, baggy brown
  plaid cropped pants, dark blue socks with orange stripe, chunky
  white sneakers, fingerless glove, creature pouches/straps.
- Wingman: small round yellow-green blob with tiny horns/ears and big
  eyes — **in every frame** (owner revision 2026-12-22, see pet table
  below). Pale teal motion arcs in shake 41, teal speed trail in
  dash 43.
- Dizzy: small round blue blob, sleepy half-closed eyes, side fins,
  head curl — sleep cameo in 45. Mosh: small round green blob with a
  leaf sprout — idle cameos in 1 and 44.
- Held/swing 5–10: grabbed by his vest collar/scruff, stretched up to
  a grip point above his head.
- Style: clean anime cel shading, thin dark outlines, no logos/text,
  no guns. Source sheets on flat solid **magenta** (Gekko/Wingman are
  green, so green chroma would key out the character).

Palette: hair `#A8E63A`–`#C6F542`; vest `#5E9E2E`–`#7FBF3A`; tee
purple `#5B3A8E`; pouch device green `#3ED63E` on black; pants brown
plaid `#5A4632`; socks `#26355E` with orange stripe; sneakers
`#F2EFE6`; skin `#B97A4E`; Wingman `#CDE64A`–`#8FD63A`.

## Canvas and anchors (256×256)

Floor 128,256; standing height ~209px; held grip (128,8), swing grip
(128,16); wall grip x=24 (bbox left 8); ceiling grip 128,8 (both hands
overhead, top y=6); windowsill seat 128,168 (aligned via per-frame
seat offsets in `src/process_frames.py`); pull-up top-right.
`hanami-pet.json` in ZIP: grabWall/climbWall x=24,
grabCeiling/climbCeiling 128,8, jump=22, sitDangle 30–33 @128,168,
sleep=45, wave=29, fidgets 40/41/42/46.

## 46-frame plan

1 stand; 2–3 walk; 4 fall; 5–6 resist held by collar; 7–10 swing
pendulum; 11 front sit; 12–14 wall climb; 15 wall look-down; 16 wall
slide; 17 push-off leap; 18 squash land; 19 recover; 20 creep; 21
sprawl sleep; 22 jump + Wingman; 23–25 ceiling hang leg-swing; 26 sit
look-up; 27 sit grumpy; 28 sit leg-swing; 29 sit wave; 30–33
side-profile windowsill dangle phases; 34 Wingman trot overhead; 35
Wingman slipping; 36 pull-up hang; 37 climb-reach; 38 splat; 39
on-back; 40 stretch-yawn; 41 shake + teal arcs; 42 run crouch; 43
dash stride + Wingman + teal trail; 44 head-tilt; 45 curled sleep +
Wingman; 46 wake stretch.

## Pet integration (owner revision 2026-12-22, v1.0.1)

Owner: Wingman always beside him; hanging = Wingman hangs from his
leg; climbing = Wingman on his back; the other pets only sometimes —
one in an idle animation, one while sleeping instead of Wingman.
Implemented by compositing (`src/process_revision.py`, idempotent from
pristine `src/frames-base/`; **do not re-run `process_frames.py`** —
it would wipe the revision). Wingman poses (hop / cling arms-up /
back-ride / sit-wave) generated on magenta in
`src/pet-sprite-sheet-wingman.webp`; Dizzy/Mosh in
`src/pet-sprite-sheet-dizzy-mosh.webp`; extracted sprites in
`src/pet-sprites/`. Gekko himself was not regenerated. Frames
22/34/35/43/45 already had Wingman baked in and are untouched except
45's Dizzy addition.

| Frames | Pet placement |
| --- | --- |
| 1 stand | Wingman sit-wave at his feet (left) + **Mosh** idle cameo (right) |
| 2–3 walk | Wingman hopping ahead of him, bobbing (3 airborne) |
| 4 fall | Wingman cling-pose falling beside his hand |
| 5–10 held/swing | Wingman clinging to his leg, arms up gripping, tilt follows swing direction |
| 11 sit | Wingman sit-wave beside him (left) |
| 12–14 wall climb | Wingman riding on his back |
| 15 wall look-down, 16 wall slide | Wingman on his back / trailing at his back |
| 17 push-off leap | Wingman hopping after him (flipped, frame faces right) |
| 18–19 land/recover | Wingman sit-wave beside him (right) |
| 20 creep | Wingman riding on his back |
| 21 sprawl sleep | Wingman closed-eye sit on his hip |
| 22 jump | Wingman beside him (baked in) |
| 23–25 ceiling | Wingman clinging to his leg |
| 26–29 sits | Wingman sit-wave beside him, side/flip varies (29 waving back) |
| 30–33 windowsill | Wingman sitting beside him on the sill (seat line), side varies |
| 34 trot, 35 slipping | Wingman overhead / slipping (baked in) |
| 36 pull-up, 37 climb-reach | Wingman hanging off his leg/foot |
| 38 splat | Wingman sit on his hip |
| 39 on-back, 40 yawn | Wingman sit-wave beside him (right) |
| 41 shake, 42 run crouch | Wingman hopping beside/trailing him |
| 43 dash | Wingman dashing beside him (baked in) |
| 44 head-tilt idle | Wingman sit-wave (left) + **Mosh** idle cameo (right) |
| 45 curled sleep | **Dizzy** curled sleepy beside his head; baked-in curled Wingman stays at his feet (sleep slot shared rather than erasing Wingman — 21 is the Wingman-only sleep frame) |
| 46 wake stretch | Wingman hopping beside him (right) |

Revision quirks: cling sprites grip the front of the leg (arms
overlapping it) rather than being hidden behind it; back-ride
Wingman is a side/back three-quarter blob overlapping the pouch edge;
windowsill Wingman sits at sill height but his feet don't dangle;
Mosh has a leaf sprout (stylised, not canonical); Dizzy in 45 slightly
overlaps Gekko's hair. No magenta fringe visible at contact-sheet
scale; anchors unchanged.

## Status / QA (2026-12-22)

- [x] Master reference, all 46 frames, contact sheets, previews,
  `dist/Gekko-Chibi.zip`, `pack.json`, bundle staged + uploaded
- [ ] Owner final approval; catalogue/release (owner publishes)

Identity held across all 46: lime-green swept hair, brown skin, green
vest with round pouch device, purple tee, brown plaid pants, white
sneakers; Wingman readable in all 46 (baked in 22/34/35/43/45, composited elsewhere); no extra limbs/logos.
Magenta fringe measured 0px in nearly every frame (max 3px in swing
frames). Processing is one script (`src/process_frames.py`, mirrors
chamber-chibi with magenta-excess keying `min(r,b)-g` + despill);
sheet 1–10 is a 5×2 grid, the rest 3×3, mains assigned by row/x order
and detached extras (Wingman, teal arcs/trail) to the nearest body.
Sheet 29–37 generated order was wave, windowsill ×4, pull-up, trot,
slipping, climb-reach — remapped in processing. Swing 7–10 are
derived by rotating the pose-6 raw (-12/+12/-20/+20 degrees) so body
hangs left of grip in 7/9, right in 8/10, far ends biggest tilt, grip
pinned at x=128 — generated 7–10 bodies were near-horizontal.

Quirks: walk 2/3 near-identical stride; held collar 5 is a wide green
cone/spike, 6–10 a thinner spike (reads partly like a party hat);
wall climb 12–14 hands flat-palmed rather than gripping; wall slide
16 is upright airborne rather than pressed to the wall (rescaled to
match); push-off 17 faces right (leaping away from the wall); dizzy
spirals 18/19/38/39 are large; ceiling 23 hangs full canvas height,
24 foot touches left canvas edge; sits 26–28 ~175–187px tall (smaller
than sit 11, sheet scale); windowsill 31 legs forward, 32 legs back
with arm lift (seat line aligned); dash 43 character smaller than
sheet scale (width-capped so trail + Wingman fit); shake 41 arcs are
pale teal crescents.

Validation: `validate_pack.py --full` OK (46 frames, 256×256,
climb/ceiling/sit/sleep, custom mapping warning). v1.0.0 ZIP was
1,666,566 bytes. v1.0.1 (pet revision) ZIP 1,846,854 bytes, sha256
`bf943bbe84a01f475f43a38508c0472be68d844844a9479149fd6687bee6feb1`,
re-validated `--full` OK after the revision.

## v1.0.2 walk-phase fix (2026-12-23)

Owner audit: old shime2/3 were near-identical same phase (near arm back,
far arm forward, same stride) — not contralateral. Regenerated matched
pair (`src/pose-fix-walk-shime{2,3}.webp` magenta screen, Gekko alone,
processed by `src/process_frames_walkfix2.py`; old frames backed up as
`src/frames/shime{2,3}-pre-walkfix2.png`). shime2 near leg + far arm
forward, far leg + near (tattooed) arm back; shime3 opposite; far limbs
darker shaded. Wingman hop composited at the revision walk placements;
Gekko-only bodies also in `src/frames-base/` so `process_revision.py`
re-runs keep the fix. Height 209px = shime1, baseline y=256. Head reads
slightly less chibi than shime1. ZIP 1,849,128 bytes, sha256
a7110c95e0367abc4f58c1ff1c834c370c50208191d9a1e960e40aa02253b47e,
`validate_pack.py --full` passes.

## v1.0.3 sit-on-edge frame 32 fix (2026-12-23)

Owner change request: "Sit on edge, frame 32 is weirdly made, update it"
(old 32: legs kicked back with one arm raised behind his head, reading as
falling off the sill). Regenerated as a natural swing-back phase by
editing shime33 (`src/pose-fix-shime32-sit.webp` magenta screen, Gekko
alone; processed by `src/process_frames_sitfix32.py`; old frame backed up
as `src/frames/shime32-pre-sitfix.png`): seated side-profile facing left,
both arms down gripping the sill beside his hips like 30/33, legs swung
back under the seat, knees bent, feet tucked down-back. 210px tall, top
y=34 (head line matches 30/33), bbox centred x=128 on the 128,168
sitDangle anchor; Wingman sit composited at the revision placement
(52,186); Gekko-only body in `src/frames-base/` so revision re-runs keep
it. Slightly softer detail than neighbours (edited from the 256px frame).
ZIP 1,847,710 bytes, sha256
a7929d64e0ac89b12e6c260d4502bc368dd60b510f57c3e42a3b608b41ede504,
`validate_pack.py --full` passes. Awaiting owner re-approval.
