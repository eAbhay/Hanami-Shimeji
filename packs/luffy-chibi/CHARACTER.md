# Luffy Chibi — character bible

Slug: `luffy-chibi`. Eleventh pack from the owner-confirmed queue
(`docs/PACK-QUEUE.md`, 2026-12-22), built full-pipeline with no stage
gates by the queue worker. Fan-work pack: Monkey D. Luffy and One
Piece belong to Eiichiro Oda / Shueisha; `pack.json` carries author/
character/rights/licence/attribution metadata. Awaiting owner final
approval in the Shimeji Pack Queue space before publishing.

`src/luffy-outfit-reference.jpg` is third-party promotional/merchandise
art used only as a generation reference — **never publish it**
(exclude from bundles). `src/` is working material, not release
content.

## Locked design

Humanoid chibi Monkey D. Luffy, classic pre-Gear-5 look. No cat
ears/tail, no white hair.

- Proportions: oversized head ~55% of height, tiny body, stubby limbs.
- Hair/hat: messy black hair under his signature wide-brim straw hat
  with red band, worn in most frames (may hang on his back by its
  string in sleep/wall frames, worn preferred).
- Face: light tan skin, small scar under his left eye, big grin;
  expressions allowed (struggle 5–10, spiral dizzy eyes 18/19/38/39,
  yawn 40/46, closed-eye sleep 21/45, determined 44).
- Outfit: red open vest/shirt over bare chest, blue shorts with white
  fur trim at hems, yellow sash tied at waist, simple sandals.
- Extras: stand grinning holding hat brim 1; stretched rubber arm
  reaching up-left in jump 22; big meat-on-bone carried overhead in
  trot 34, slipping in 35; dash 43 with stretched rubber arm trailing
  right + motion lines; determined fist-pump / Gomu Gomu no Pistol
  arm-windup 44; curled sleep hugging the meat bone, hat over face
  45; sprawl sleep with snot bubble 21; stretch-yawn with
  rubber-stretched arms 40; shake 41.
- Held/swing 5–10: held by the top of his straw hat, hat crown
  stretched/pinched up to a grip point above his head, body dangling
  below.
- Style: clean anime cel shading, thin dark outlines, no logos/text.
  Source sheets on flat solid **green** (red/blue/yellow/straw keys
  cleanly; no green clothing/props/effects).

Palette: straw hat `#E3C078` with red band `#C1272D`; hair `#1A1A1E`;
skin `#F2C49B`; red vest/shirt `#D62828`; blue shorts `#2B5EA7` with
white fur trim; yellow sash `#F2B705`; sandals tan/brown; meat
`#B5542D` with cream bone.

## Canvas and anchors (256×256)

Floor 128,256; standing height ~209px; held/swing grip (128,12) in
all of 5–10; wall grip x=24 (bbox left 8); ceiling grip 128,8 (both
hands overhead, top y=6); windowsill seat 128,168 (aligned via
per-frame seat offsets in `src/process_frames.py`); pull-up top-right.
`hanami-pet.json` in ZIP: grabWall/climbWall x=24, grabCeiling/
climbCeiling 128,8, jump=22, sitDangle 30–33 @128,168, sleep=45,
wave=29, fidgets 40/41/42/46.

## 46-frame plan

1 stand grinning holding hat brim; 2–3 walk; 4 fall; 5–6 resist held
by hat top; 7–10 swing pendulum; 11 front sit; 12–14 wall climb;
15 wall look-down; 16 wall slide; 17 push-off leap; 18 squash land;
19 recover; 20 creep; 21 sprawl sleep + snot bubble; 22 jump +
stretched rubber arm up-left; 23–25 ceiling hang leg-swing; 26 sit
look-up; 27 sit grumpy; 28 sit leg-swing; 29 sit wave; 30–33
side-profile windowsill dangle phases; 34 meat-on-bone trot overhead;
35 meat slipping; 36 pull-up hang; 37 climb-reach; 38 splat; 39 on
back; 40 stretch-yawn rubber arms; 41 shake; 42 run crouch; 43 dash
stride + stretched arm trailing right + motion lines; 44 fist-pump
arm-windup; 45 curled sleep hugging meat bone, hat over face;
46 wake stretch.

## Status / QA (2026-12-22)

- [x] Master reference, all 46 frames, contact sheets, previews,
  `dist/Luffy-Chibi.zip`, `pack.json`
- [ ] Owner final approval; catalogue/release (owner publishes;
  bundle staged + uploaded to the queue space by the worker)

Identity held across all 46: straw hat with red band worn throughout,
black hair, scar under left eye, red open shirt, blue fur-trim shorts,
yellow sash, sandals; rubber arm readable in 22/40/43, meat-on-bone
in 34/35/45, snot bubble in 21; no extra limbs/logos, no white hair.
Green fringe measured 0px in every frame. Processing is one script
(`src/process_frames.py`, mirrors gojo/anya green key+despill); sheet
1–10 is a 5×2 grid, the rest 3×3, mains (>=20000px) assigned by
centroid grid cell and detached extras (meat 35, snot bubble 21,
motion arcs 41, dash lines 43) to the nearest body. Swing 7–10 are
derived by rotating the pose-6 raw (-12/+12/-20/+20 degrees) so body
hangs left of grip in 7/9, right in 8/10, far ends biggest tilt,
grip pinned at (128,12) in all of 5–10. Windowsill seat line
verified at y=168 in all of 30–33 with a line overlay. Sheet 38–46
drew curled-sleep and fist-windup swapped in the bottom row, so
processing swaps frames 44/45 back (sleep=45).

Quirks: walk 2/3 near-identical stride; held hat 5–10 stretches into
a tall cone (reads a little wizard-hat) so the body sits smaller, and
swing 9 is slightly smaller than 10; wall climb 12–16 hands
flat-palmed rather than gripping; windowsill 31 legs swung forward
rather than dangling (seat line aligned); creep 20 is prone
push-up-like; stretch-yawn 40 and dash 43 character smaller so the
whole rubber arm/fist fits the canvas; fist-windup 44 reads more as
a forward punch than a pulled-back wind-up; chest X scar (post-
timeskip) present consistently; meat in 35 floats high so the body
is slightly small; fall 4 is bottom-anchored like the template packs.

Validation: `validate_pack.py --full` OK (46 frames, 256×256,
climb/ceiling/sit/sleep, custom mapping warning). ZIP 2,368,481
bytes, sha256
`fcde82836190590cf385aa7c8dc97b40b9c73cf3f594dd66ee2fc141963bb16b`.

Walk fix 2026-12-23 (v1.0.2): shime3 duplicated shime2's stride phase;
redrawn opposite phase (camera-side arm forward, far leg forward, far
arm back, camera-side leg toe-off back; strict side profile facing
left, bbox 69,48–186,256 vs shime2 66,48–189,256, fringe 0px) from
`src/pose-fix-shime3-walk.webp` via `src/process_walkfix.py`. Old frame
backed up as `src/frames/shime3-pre-walkfix.png`. Do not re-run
`src/process_frames.py` without then re-running `process_walkfix.py`.
ZIP 2,348,248 bytes, sha256
`e9da31dd9a5f308bc3fe24775b626f4a7e58e24736cf62af21ac285f516f1f3b`.
