# Frieren Chibi — character bible

Slug: `frieren-chibi`. From the owner-confirmed queue
(`docs/PACK-QUEUE.md`, 2026-12-22), built full-pipeline with no stage
gates by the queue worker. Fan-work pack: Frieren and Frieren: Beyond
Journey's End belong to Kanehito Yamada, Tsukasa Abe and Shogakukan;
`pack.json` carries author/character/rights/licence/attribution
metadata. Awaiting owner final approval in the Shimeji Pack Queue
space before publishing.

`src/frieren-outfit-reference.jpg` is third-party promotional art
used only as a generation reference — **never publish it** (exclude
from bundles). `src/` is working material, not release content.

## Locked design

Humanoid chibi Frieren. No cat ears/tail — elf ears are long and
pointy, sticking out sideways. Staff only in extras frames, not
carried in every frame.

- Proportions: oversized head ~55% of height, tiny body, stubby limbs.
- Hair: very long silver-white hair in two low twin tails reaching
  past her waist, centre-parted fringe.
- Face: pale skin, long pointy elf ears sideways, teal-green eyes
  (teal-green so the chroma key survives; small area), red teardrop
  gem earrings, sleepy deadpan expression as default.
- Outfit: white mage dress with gold trim and black/gold collar
  detail, white capelet/shawl over the shoulders, brown belt, white
  tights, brown boots.
- Extras: small grimoire held in stand 1; flower-field magic in jump
  22 (pink/white/blue flowers and petals swirling — NO green
  leaves/stems); wooden staff with red gem carried overhead in trot
  34, slipping in 35; white/pale-blue magic trail streaming right in
  dash 43; reading a grimoire with sparkles, deadpan, in 44; curled
  sleep hugging a small treasure/mimic chest in 45 (else plain curled
  with twin tails as blanket); deadpan pout in sit-grumpy 27; very
  sleepy stretch-yawn 40; sprawl sleep 21.
- Held/swing 5–10: grabbed by the top of her head hair, hair stretched
  up between the twin tails to a grip point above her head, twin
  tails dangling.
- Style: clean anime cel shading, thin dark outlines, no logos/text.
  Source sheets on flat solid **green**; no green clothing/props/
  effects (teal-green eyes only, small area). Preview background
  deep teal-slate so white hair/dress read well.

Palette: hair `#E8EAF2`–`#F4F5FA` silver-white; dress/capelet white
`#FAFAF7` with gold trim `#C9A227`–`#D9B84A`; collar black `#1C1C22`
with gold; belt/boots brown `#7A5230`–`#8A6238`; tights white
`#F2F2EE`; eyes teal-green `#1E8A7A`; earring/staff gem red `#C81E2B`;
staff wood `#8A5A33`; skin `#F6DFCE`.

## Canvas and anchors (256×256)

Floor 128,256; standing height ~209px; held/swing grip (128,12) in
all six held frames 5–10; wall grip x=24 (bbox left 8); ceiling grip
128,8 (both hands overhead, top y=6); windowsill seat 128,168
(aligned via per-frame seat offsets in `src/process_frames.py`);
pull-up top-right. `hanami-pet.json` in ZIP: grabWall/climbWall
x=24, grabCeiling/climbCeiling 128,8, jump=22, sitDangle 30–33
@128,168, sleep=45, wave=29, fidgets 40/41/42/46.

## 46-frame plan

1 stand holding small grimoire; 2–3 walk; 4 fall; 5–6 resist held by
head hair; 7–10 swing pendulum; 11 front sit; 12–14 wall climb; 15
wall look-down; 16 wall slide; 17 push-off leap; 18 squash land; 19
recover; 20 creep; 21 sprawl sleep; 22 jump + flower-field magic;
23–25 ceiling hang leg-swing; 26 sit look-up; 27 sit deadpan pout;
28 sit leg-swing; 29 sit wave; 30–33 side-profile windowsill dangle
phases; 34 staff trot overhead; 35 staff slipping; 36 pull-up hang;
37 climb-reach; 38 splat; 39 on back; 40 stretch-yawn (very sleepy);
41 shake + motion arcs; 42 run crouch; 43 dash stride + white/pale-
blue magic trail; 44 reading grimoire + sparkles; 45 curled sleep
hugging treasure chest; 46 wake stretch.

## Status / QA (2026-12-22)

- [x] Master reference, all 46 frames, contact sheets, previews,
  `dist/Frieren-Chibi.zip`, `pack.json`
- [ ] Owner final approval; catalogue/release (owner publishes)

Identity held across all 46: silver-white twin tails, pointy elf
ears, teal-green eyes, red earrings, white/gold dress and capelet,
brown boots; grimoire in 1/44, flower-field magic (pink/white/blue,
no green) in 22, staff overhead 34 / slipping 35, magic trail 43,
treasure chest hug 45; no extra limbs/logos. Green fringe measured
0px in every frame. Processing is one script
(`src/process_frames.py`, mirrors yoru-chibi green key+despill);
sheet 1–10 is a 5×2 grid, the rest 3×3, mains (>=20000px) assigned
by centroid grid cell and detached extras (flowers, sparkles, trail)
to the nearest body, except extras near wake 46 are dropped. Swing
7–10 are derived by rotating the pose-6 raw (-12/+12/-20/+20
degrees) so body hangs left of grip in 7/9, right in 8/10, far ends
biggest tilt, grip pinned at (128,12) in all held frames 5–10.
Scales: 1–10:0.51 (stand 410px→209), 11–19:0.64, 20–28:0.60,
29–37:0.62, 38–46:0.58 (dash 43 override 0.52 so the trail reads).

Quirks: belt renders black (canon) rather than the brief's brown in
most frames, and tights render dark in some 29–46 frames (white in
1–28); stand 1 is narrow side-profile; walk 2/3 similar stride;
held head-hair 5–10 stretches into a tall spike between the twin
tails; wall climb 12–16 hands flat-palmed rather than gripping,
slide 16 reads partly as a push-off; windowsill 31 legs swung
forward horizontal rather than dangling (seat line aligned);
staff trot 34 staff is diagonal overhead, slipping 35 staff is
oversized; dash 43 trail still clips at the right canvas edge;
fall 4 is bottom-anchored like the template packs.

Validation: `validate_pack.py --full` OK (46 frames, 256×256,
climb/ceiling/sit/sleep, custom mapping warning). ZIP 2,505,670
bytes, sha256
`42996ad4021c6238f185e257a74a6a78611b31133d6a1dd0890b9cb315b38776`.
