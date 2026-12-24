# Gojo Chibi — character bible

Slug: `gojo-chibi`. Ninth pack from the owner-confirmed queue
(`docs/PACK-QUEUE.md`, 2026-12-22), built full-pipeline with no stage
gates by the queue worker. Fan-work pack: Gojo Satoru and Jujutsu
Kaisen belong to Gege Akutami / Shueisha; `pack.json` carries
author/character/rights/licence/attribution metadata. Awaiting owner
final approval in the Shimeji Pack Queue space before publishing.

`src/gojo-outfit-reference.jpg` is third-party promotional art used
only as a generation reference — **never publish it** (exclude from
bundles). `src/` is working material, not release content.

## Locked design

Humanoid chibi Gojo Satoru. No cat ears/tail/whiskers/paws.

- Proportions: oversized head ~55% of height, tiny body, stubby limbs.
- Hair: tall spiky white hair sweeping up, pale lavender shading.
- Face: light skin, black blindfold over eyes in most frames, smug
  grin; expressions allowed (grumpy 5–10/27, dizzy 18/19/38/39, yawn
  40/46, closed-eye sleep 21/45). Frame 44 only: blindfold lifted
  with one hand revealing bright blue Six Eyes, grinning.
- Outfit: dark navy-black high-collar zip jacket (Jujutsu High
  uniform) with central placket, black trousers, black shoes.
- Extras: small sweet in stand 1 (optional); purple Hollow Purple
  orb in jump 22; glowing blue orb carried overhead in trot 34, red
  orb slipping in 35; blue energy trail streaming right in dash 43;
  blindfold-lift Six Eyes in 44; curled sleep hugging a small
  kikufuku sweet bag/box in 45; pale blue motion arcs in shake 41.
  Effects solid blue/red/purple only — no green effects (chroma key).
- Held/swing 5–10: grabbed by the top of his spiky hair / blindfold
  knot stretched up to a grip point above his head.
- Style: clean anime cel shading, thin dark outlines, no logos/text.
  Source sheets on flat solid **green** (Gojo is white/navy/black,
  keys cleanly).

Palette: hair `#FFFFFF` with `#C9C4E8` lavender shade; blindfold
`#101014`; jacket `#1A1C2E`–`#262A44`; trousers `#14141C`; shoes
`#0E0E12`; skin `#F6D7B8`; Six Eyes / blue orb `#29A8E8`–`#1B6FD9`;
red orb `#E83A2E`; Hollow Purple `#8B3FE8`–`#6A1FD9`.

## Canvas and anchors (256×256)

Floor 128,256; standing height ~209px; held/swing grip (128,12) in
all six held frames 5–10; wall grip x=24 (bbox left 8); ceiling grip
128,8 (both hands overhead, top y=6); windowsill seat 128,168
(aligned via per-frame seat offsets in `src/process_frames.py`);
pull-up top-right. `hanami-pet.json` in ZIP: grabWall/climbWall x=24,
grabCeiling/climbCeiling 128,8, jump=22, sitDangle 30–33 @128,168,
sleep=45, wave=29, fidgets 40/41/42/46.

## 46-frame plan

1 stand (small sweet); 2–3 walk; 4 fall; 5–6 resist held by
hair/blindfold knot; 7–10 swing pendulum; 11 front sit; 12–14 wall
climb; 15 wall look-down; 16 wall slide; 17 push-off leap; 18 squash
land; 19 recover; 20 creep; 21 sprawl sleep; 22 jump + purple Hollow
Purple orb; 23–25 ceiling hang leg-swing; 26 sit look-up; 27 sit
grumpy; 28 sit leg-swing; 29 sit wave; 30–33 side-profile windowsill
dangle phases; 34 blue-orb trot overhead; 35 red orb slipping; 36
pull-up hang; 37 climb-reach; 38 splat; 39 on back; 40 stretch-yawn;
41 shake + pale blue arcs; 42 run crouch; 43 dash stride + blue trail
streaming right; 44 blindfold lifted, blue Six Eyes; 45 curled sleep
hugging kikufuku bag/box; 46 wake stretch.

## Status / QA (2026-12-22)

- [x] Master reference, all 46 frames, contact sheets, previews,
  `dist/Gojo-Chibi.zip`, `pack.json`
- [ ] Owner final approval; catalogue/release (owner publishes;
  bundle staged + uploaded to the queue space)

Identity held across all 46: tall spiky white hair, black blindfold,
dark navy-black high-collar uniform; purple Hollow Purple orb readable
in 22, blue orb in 34, red orb in 35, blue trail in 43, blindfold-lift
blue Six Eyes in 44, kikufuku bag in 45; no extra limbs/logos. Green
fringe measured 0px in every frame. Processing is one script
(`src/process_frames.py`, mirrors yoru-chibi green key+despill);
sheet 1–10 is a 5×2 grid, the rest 3×3, mains (>=20000px) assigned by
centroid grid cell and detached extras (red orb, motion arcs) to the
nearest body. Scales: 1–10:0.431 (stand 485px→209), 11–37:0.60,
38–46:0.56. Swing 7–10 are derived by rotating the pose-6 raw
(-12/+12/-20/+20 degrees) so body hangs left of grip in 7/9, right in
8/10, far ends biggest tilt, grip pinned at (128,12) in all held
frames 5–10. Windowsill seat line aligned at y=168 across 30–33.
Frame 35 gets extra despill/olive-rim cleanup around the red orb
(its glow keyed to a green-yellow rim).

Quirks: stand 1 is front-facing with a tiny pink sweet; walk 2/3
similar stride; held 6 and swing 7–10 clutch the stretched hair
strand with both hands (grip reads as a hair strand in hand), held 5
hair stretches into a tall spike; wall climb 12–16 hands flat-palmed
rather than gripping; ceiling 23 feet reach the canvas bottom;
sit look-up 26 head is level rather than tilted up; blue orb 34 shows
one hand on the orb; dash 43 blue trail clips at the right canvas
edge (keeps character at sheet scale); kikufuku in 45 reads as a
small pink/white sweet bag; fall 4 is bottom-anchored like the
template packs.

Validation: `validate_pack.py --full` OK (46 frames, 256×256,
climb/ceiling/sit/sleep, custom mapping warning). ZIP 1,642,126
bytes, sha256
`b961df7ab17e01f93476d2b2a4b89da6ebb7f6eb62b4471de3df43448b948ab7`.
