# Yoru Chibi — character bible

Slug: `yoru-chibi`. Eighth pack from the owner-confirmed queue
(`docs/PACK-QUEUE.md`, 2026-12-22), built full-pipeline with no stage
gates by the queue worker. Fan-work pack: Yoru and Valorant belong to
Riot Games; `pack.json` carries author/character/rights/licence/
attribution metadata. Awaiting owner final approval in the Shimeji
Pack Queue space before publishing.

`src/yoru-outfit-reference.jpg` is third-party promotional/concept art
used only as a generation reference — **never publish it** (exclude
from bundles). `src/` is working material, not release content.

## Locked design

Humanoid chibi Yoru. No cat ears/tail/whiskers/paws, no gun.

- Proportions: oversized head ~55% of height, tiny body, stubby limbs.
- Hair: spiky swept-up dark navy-black with one bright blue front streak.
- Face: light skin, sharp confident smirk, dark eyes; expressions
  allowed (grumpy 5–10/27, spiral dizzy eyes 18/19/38/39, yawn
  40/46, closed-eye sleep 21/45).
- Outfit (per official concept art): royal-blue bomber jacket, high
  collar, orange diagonal zip, orange skull patch on sleeve, white
  abstract chest graphic (no letters), dark shirt, brown belt/sash,
  black slim pants with grey thigh straps, blue fingerless gloves,
  chunky black sneakers with bright orange laces.
- Extras: glowing blue dimensional rift portal ring in jump 22,
  rift orb carried overhead in trot 34, slipping in 35, blue
  teleport/rift shard trail in dash 43, white-and-orange oni mask
  held beside face in 44, pale blue motion arcs in shake 41.
- Held/swing 5–10: grabbed by the back of his jacket collar, collar
  fabric stretched up to a grip point above his head.
- Style: clean anime cel shading, thin dark outlines, no logos/text,
  no guns. Source sheets on flat solid **green** (Yoru is blue/orange,
  keys cleanly).

Palette: hair `#14213D` with blue `#1B5FD9` streak; jacket royal blue
`#1D3FAE`–`#2456D6`, orange `#F26A1B` zip/patch/laces; belt brown
`#6B4A2F`; pants `#14161C` with grey straps; sneakers `#1A1C22`;
skin `#F2C49B`; rift effects cyan-blue `#29C5E8`–`#1B7FD9`.

## Canvas and anchors (256×256)

Floor 128,256; standing height 209px; held grip (128,8), swing grip
(128,16); wall grip x=24 (bbox left 8); ceiling grip 128,8 (both hands
overhead, top y=6); windowsill seat 128,168 (aligned via per-frame
seat offsets in `src/process_frames.py`); pull-up top-right.
`hanami-pet.json` in ZIP: grabWall/climbWall x=24, grabCeiling/
climbCeiling 128,8, jump=22, sitDangle 30–33 @128,168, sleep=45,
wave=29, fidgets 40/41/42/46.

## 46-frame plan

1 stand; 2–3 walk; 4 fall; 5–6 resist held by collar; 7–10 swing
pendulum; 11 front sit; 12–14 wall climb; 15 wall look-down; 16 wall
slide; 17 push-off leap; 18 squash land; 19 recover; 20 creep; 21
sprawl sleep; 22 jump + rift portal ring; 23–25 ceiling hang
leg-swing; 26 sit look-up; 27 sit grumpy; 28 sit leg-swing; 29 sit
wave; 30–33 side-profile windowsill dangle phases; 34 rift-orb trot
overhead; 35 orb slipping; 36 pull-up hang; 37 climb-reach; 38 splat;
39 on back; 40 stretch-yawn; 41 shake + pale blue arcs; 42 run
crouch; 43 dash stride + rift trail; 44 oni mask; 45 curled sleep;
46 wake stretch.

## Status / QA (2026-12-22)

- [x] Master reference, all 46 frames, contact sheets, previews,
  `dist/Yoru-Chibi.zip`, `pack.json`
- [ ] Owner final approval; bundle staging/upload, catalogue/release
  (parent worker / owner publishes)

Identity held across all 46: navy spiky hair + blue streak, royal-blue
jacket with orange zip/skull patch, brown belt, black pants, orange
laces; rift ring readable in 22, orb in 34/35, trail in 43, oni mask
in 44; no extra limbs/logos. Green fringe measured 0px in every
frame. Processing is one script (`src/process_frames.py`, mirrors
neon-chibi green key+despill); sheet 1–10 is a 5×2 grid, the rest 3×3,
mains (>=20000px) assigned by centroid grid cell and detached extras
(rift shards, arcs) to the nearest body, except extras near wake 46
are dropped (dash-trail shards overflowed into that cell). Swing 7–10
are derived by rotating the pose-6 raw (-12/+12/-20/+20 degrees) so
body hangs left of grip in 7/9, right in 8/10, far ends biggest tilt,
grip pinned at x=128.

Quirks: stand 1 is narrow side-profile; walk 2/3 similar stride;
held collar 5–10 stretches into a tall blue spike merging with his
hair (reads partly like a hood/flame); wall climb 12–16 hands
flat-palmed rather than gripping; windowsill 31 legs swung forward
horizontal rather than dangling (seat line aligned); ceiling 25 foot
nearly touches left edge; pull-up 36 slightly small; dash 43 rift
trail clips at right canvas edge (keeps character at sheet scale);
fall 4 is bottom-anchored like the template packs.

Validation: `validate_pack.py --full` OK (46 frames, 256×256,
climb/ceiling/sit/sleep, custom mapping warning). ZIP 1,838,543
bytes, sha256
`e03369fe50d82596e3730fca8cd36088881730695e28cc11496ac18758da7b3c`.
