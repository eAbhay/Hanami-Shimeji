# Neon Chibi — character bible

Slug: `neon-chibi`. Seventh pack from the owner-confirmed queue
(`docs/PACK-QUEUE.md`, 2026-12-22), built full-pipeline with no stage
gates by the queue worker. Fan-work pack: Neon and Valorant belong to
Riot Games; `pack.json` carries author/character/rights/licence/
attribution metadata. Awaiting owner final approval in the Shimeji
Pack Queue space before publishing.

`src/neon-outfit-reference.png` is third-party promotional art used
only as a generation reference — **never publish it** (exclude from
bundles). `src/` is working material, not release content.

## Locked design

Humanoid chibi Neon. No cat ears/tail/whiskers/paws, no gun.

- Proportions: oversized head ~55% of height, tiny body, stubby limbs.
- Hair: electric-blue with bright yellow streaks/tips, two high twin
  tails.
- Face: warm brown skin, energetic grin, blue eyes, small white
  lightning marking on forehead/cheek; expressions allowed (grumpy
  5–10/27, spiral dizzy eyes 18/19/38/39, yawn 40/46, closed-eye
  sleep 21/45).
- Outfit (per official art): dark navy cropped armoured vest with
  cyan-blue panels and gold accents over a dark top, muted purple
  midriff band, dark navy leggings with bright blue stripes,
  fingerless gloves with gold cuffs, chunky dark sneakers, glowing
  cyan energy lines on arms/legs.
- Extras: glowing blue-yellow energy orb carried overhead in trot 34,
  slipping in 35; electric blue-yellow dash trail + lightning streaks
  in 43; lightning swirl in jump 22; pale blue motion arcs in shake 41.
- Held/swing 5–10: grabbed by her hair, twin tails gathered and
  stretched up to a grip point above her head.
- Style: clean anime cel shading, thin dark outlines, no logos/text,
  no guns. Source sheets on flat solid **green** (Neon is blue/yellow,
  keys cleanly).

Palette: hair `#1B5FD9`–`#2E9BE6` with yellow `#F5D93A` streaks; vest
navy `#1C2A4A` with cyan `#29C5E8` panels and gold `#C9A227`; midriff
purple `#6B5570`; leggings `#1A2438` with blue stripes; sneakers
`#232838`; skin `#A96A42`; energy orb/trail cyan-blue + yellow.

## Canvas and anchors (256×256)

Floor 128,256; standing height ~208px; held grip (128,8), swing grip
(128,16); wall grip x=24 (bbox left 8); ceiling grip 128,8 (both hands
overhead, top y=6); windowsill seat 128,168 (aligned via per-frame
seat offsets in `src/process_frames.py`, checked against a y=168 line
overlay); pull-up top-right. `hanami-pet.json` in ZIP:
grabWall/climbWall x=24, grabCeiling/climbCeiling 128,8, jump=22,
sitDangle 30–33 @128,168, sleep=45, wave=29, fidgets 40/41/42/46.

## 46-frame plan

1 stand; 2–3 walk; 4 fall; 5–6 resist held by hair; 7–10 swing
pendulum; 11 front sit; 12–14 wall climb; 15 wall look-down; 16 wall
slide; 17 push-off leap; 18 squash land; 19 recover; 20 creep; 21
sprawl sleep; 22 jump + lightning swirl; 23–25 ceiling hang leg-swing;
26 sit look-up; 27 sit grumpy; 28 sit leg-swing; 29 sit wave; 30–33
side-profile windowsill dangle phases; 34 energy-orb trot overhead; 35
orb slipping; 36 pull-up hang; 37 climb-reach; 38 splat; 39 on-back;
40 stretch-yawn; 41 shake + pale blue arcs; 42 run crouch; 43 dash
stride + electric trail; 44 head-tilt; 45 curled sleep; 46 wake
stretch.

## Status / QA (2026-12-22)

- [x] Master reference, all 46 frames, contact sheets, previews,
  `dist/Neon-Chibi.zip`, `pack.json`, bundle staged + uploaded
- [ ] Owner final approval; catalogue/release (owner publishes)

Identity held across all 46: blue/yellow twin tails, brown skin, navy
vest with cyan panels, purple midriff, striped leggings, chunky
sneakers; energy orb readable in 34/35, dash trail in 43; no extra
limbs/logos. Green fringe measured 0px in every frame. Processing is
one script (`src/process_frames.py`, mirrors chamber/reyna green
key+despill); sheet 1–10 is a 5×2 grid, the rest 3×3, mains assigned
by centroid grid cell (row-cluster sorting swapped 15/16 and 45/46 on
these sheets) and detached extras (orb, lightning, arcs/trail) to the
nearest body. Swing 7–10 are derived by rotating the pose-6 raw
(-12/+12/-20/+20 degrees) so body hangs left of grip in 7/9, right in
8/10, far ends biggest tilt, grip pinned at x=128. Held 5/6 are
height-capped to 240px so the stretched hair does not clip her feet.

Quirks: walk 2/3 similar stride; held hair 5–10 stretches into a tall
blue-yellow spike (reads partly like a flame/party hat); wall climb
12–14 near-identical, hands flat-palmed rather than gripping; wall
look-down 15 rescaled up (generated compact); wall slide 16 feet not
pressed to wall; push-off 17 faces right (leaping away from the wall);
dizzy spirals 18/19/38/39 are large; jump 22 lightning swirl is large;
ceiling 23 hangs full canvas height, 24 rescaled so foot clears the
left edge; windowsill 31/32 legs forward rather than swung back (seat
line aligned); orb trot 34 orb partly covers her face; dash 43
electric trail clips at right canvas edge (keeps character at sheet
scale); shake 41 head motion-blurred with thin arcs.

Validation: `validate_pack.py --full` OK (46 frames, 256×256,
climb/ceiling/sit/sleep, custom mapping warning). ZIP 2,307,105
bytes, sha256
`3e1b59d78c7ed7dc81dafe2b1d9f8ebd3b93a332d9b8b1b0812cc5ccf2992231`.
