# Anya Chibi — character bible

Slug: `anya-chibi`. Tenth pack from the owner-confirmed queue
(`docs/PACK-QUEUE.md`, 2026-12-22), built full-pipeline with no stage
gates by the queue worker. Fan-work pack: Anya Forger and Spy x Family
belong to Tatsuya Endo / Shueisha; `pack.json` carries
author/character/rights/licence/attribution metadata. Awaiting owner
final approval in the Shimeji Pack Queue space before publishing.

`src/anya-outfit-reference.jpg` is third-party promotional art used
only as a generation reference — **never publish it** (exclude from
bundles). `src/` is working material, not release content.

## Locked design

Humanoid extra-chibi Anya Forger (small child character). No cat
ears/tail/whiskers/paws — the black ornaments are horn-shaped hair
clips and stay in every frame.

- Proportions: oversized head ~55% of height, tiny body, stubby limbs.
- Hair: shoulder-length pink hair with fringe, two black horn-shaped
  hair ornaments with gold trim on top sides of head.
- Face: light skin, big teal-green eyes (teal-green so chroma key
  survives, small area); expressions allowed (excited starry eyes
  22/34, famous smug/grumpy face 27, yawn 40, closed-eye sleep 21/45,
  smug "heh" mind-reading 44).
- Outfit: Eden Academy uniform — black/dark dress with gold trim at
  collar, cuffs and wide gold hem band, white collar detail, red
  ribbon/bow at chest with gold brooch, white knee socks, black
  Mary Jane shoes.
- Extras: 1 stand holding a peanut; 22 jump with pink/yellow
  sparkles; 34 trot carrying a bag of peanuts overhead; 35 peanuts
  spilling/slipping; 43 dash with pink motion trail streaming right;
  44 mind-reading sparkle pose (hands to temples, sparkles around
  head, smug face); 45 curled sleep hugging Chimera plush (small
  white/pink lion-like plush); 41 pink motion arcs. Effects pink/
  yellow only — no green clothing/props/effects (chroma key).
- Held/swing 5–10: grabbed by the top of her pink hair stretched up
  between the horn ornaments to a grip point above her head.
- Style: clean anime cel shading, thin dark outlines, no logos/text.
  Source sheets on flat solid **green**.

Palette: hair `#F4A7B9`–`#EE8FA6`; ornaments `#1A1512` with gold
`#D9A83C`; dress `#241B16`–`#2E211A`; gold trim/hem `#D9A83C`–
`#E8C05A`; collar `#FFFFFF`; ribbon `#C1272D`; socks `#FFFFFF`;
shoes `#141010`; skin `#FBE3D3`; eyes teal-green `#1FA08A`.

## Canvas and anchors (256×256)

Floor 128,256; standing height ~209px; held/swing grip (128,12) in
all six held frames 5–10; wall grip x=24 (bbox left 8); ceiling grip
128,8 (both hands overhead, top y=6); windowsill seat 128,168
(aligned via per-frame seat offsets in `src/process_frames.py`);
pull-up top-right. `hanami-pet.json` in ZIP: grabWall/climbWall x=24,
grabCeiling/climbCeiling 128,8, jump=22, sitDangle 30–33 @128,168,
sleep=45, wave=29, fidgets 40/41/42/46. Preview background deep
plum/charcoal so pink hair reads well.

## 46-frame plan

1 stand holding peanut; 2–3 walk; 4 fall; 5–6 resist held by hair
top between ornaments; 7–10 swing pendulum; 11 front sit; 12–14 wall
climb; 15 wall look-down; 16 wall slide; 17 push-off leap; 18 squash
land; 19 recover; 20 creep; 21 sprawl sleep; 22 jump + sparkles,
starry eyes; 23–25 ceiling hang leg-swing; 26 sit look-up; 27 sit
smug/grumpy face; 28 sit leg-swing; 29 sit wave; 30–33 side-profile
windowsill dangle phases; 34 trot carrying peanut bag overhead,
starry eyes; 35 peanuts spilling/slipping; 36 pull-up hang; 37
climb-reach; 38 splat; 39 on back; 40 stretch-yawn; 41 shake + pink
arcs; 42 run crouch; 43 dash stride + pink trail streaming right;
44 mind-reading sparkle pose; 45 curled sleep hugging Chimera plush;
46 wake stretch.

## Status / QA (2026-12-22)

- [x] Master reference, all 46 frames, contact sheets, previews,
  `dist/Anya-Chibi.zip`, `pack.json`
- [ ] Owner final approval; catalogue/release (owner publishes;
  bundle staged + uploaded to the queue space)

Identity held across all 46: pink shoulder-length hair, black
horn-shaped ornaments in every frame, black Eden dress with gold
trim/hem, red ribbon, white socks, black Mary Janes; peanut in 1,
sparkles + starry eyes in 22, peanut bag overhead in 34, spilling
peanuts in 35, pink trail in 43, mind-reading sparkles + smug face
in 44, Chimera plush in 45, smug/grumpy sit in 27; no extra
limbs/logos. Green fringe measured 0px in every frame. Processing
is one script (`src/process_frames.py`, mirrors yoru/gojo green
key+despill); sheet 1–10 is a 5×2 grid (regenerated once: first
attempts drew 4+5 then 5+6 poses and a less-chibi stand; final sheet
matches the other sheets' proportions), the rest 3×3, mains
(>=20000px) assigned by centroid grid cell and detached extras
(sparkles, peanuts, motion arcs) to the nearest body. Scales:
1–10:0.402 (stand 520px→209; held/swing override 0.47 capped at
240px tall so head size matches), 11–19:0.60, 20–28:0.57,
29–37:0.60, 38–46:0.55. Swing 7–10 are derived by rotating the
pose-6 raw (-12/+12/-20/+20 degrees) so body hangs left of grip in
7/9, right in 8/10, far ends biggest tilt, grip pinned at (128,12)
in all held frames 5–10. Windowsill seat line aligned at y=168
across 30–33 (drawn sill lines keyed/cleared out).

Quirks: held/swing body slightly smaller than stand (long
hair strand eats canvas height); ceiling 23 is narrow with legs
straight down; sit look-up 26 head is level rather than tilted up;
trot 34 shows a second peanut bag peeking behind her head; dash 43
pink trail clips at the right canvas edge and reads a little like a
tail; Chimera in 45 is small but readable; splat 38 has a small
dizzy squiggle; fall 4 is bottom-anchored like the template packs.

Validation: `validate_pack.py --full` OK (46 frames, 256×256,
climb/ceiling/sit/sleep, custom mapping warning). ZIP 2,261,571
bytes, sha256
`c1e19b20605060a411aee8a1d58ab156ce8167be7af0ba136e29be1cfb991266`.

Walk fix 2026-12-23 (v1.0.2): shime2/3 redrawn strict left-profile
opposite phases (2: near arm back/far arm forward, near leg forward;
3: near arm forward/far arm back, far leg forward grey sock) via
`src/process_walkfix.py` from `src/pose-fix-shime2-walk.webp` (left
pose) + `src/pose-fix-shime3-walk.webp` (right pose); old frames
`shime{2,3}-pre-walkfix.png`. Height 201px = shime1, centre-x 128,
baseline y=256, fringe 0. ZIP 2,234,783 bytes, sha256
`dd603028ccabbbc7cc0e6ea9e9e6ec85f0b37b0439d8a51e58f646ce308355af`,
validate --full OK.
