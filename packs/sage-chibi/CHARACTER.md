# Sage Chibi — character bible

Slug: `sage-chibi`. Second pack from the owner-confirmed queue
(`docs/PACK-QUEUE.md`, 2026-12-22), built full-pipeline with no stage
gates by the queue worker. Fan-work pack: Sage and Valorant belong to
Riot Games; `pack.json` carries author/character/rights/licence/
attribution metadata. Awaiting owner final approval in the Shimeji
Pack Queue space before publishing.

`src/sage-outfit-reference.jpg` is third-party promotional art used
only as a generation reference — **never publish it** (exclude from
bundles). `src/` is working material, not release content.

## Locked design

Humanoid chibi Sage. No cat ears/tail/whiskers/paws, no gun.

- Proportions: oversized head ~55% of height, tiny body, stubby limbs.
- Hair: black, very long high ponytail (brown tie) flowing behind her
  past the knees, side bangs framing the face.
- Face: pale skin, big readable dark brown eyes, small calm mouth,
  expressions allowed (grumpy 27, yawn 40/46, closed-eye sleep 21/45,
  spiral dizzy eyes 38).
- Outfit: white wrap tunic with teal-blue trim (kept bluer than green
  so the green chroma key/despill does not eat it), black high collar,
  silver-grey pauldron on one shoulder, wide teal-blue sash bow at the
  waist, three faceted cyan-jade orbs at one hip, deep purple coat
  tails, dark pants, knee pads, tall black boots, teal orb earrings.
- Extras: floating faceted cyan-jade orb + solid pale-cyan energy
  swirl in jump/orb-trot/orb-slipping/dash (22, 34, 35, 43), pale
  motion arcs in shake (41).
- Style: clean anime cel shading, thin dark outlines, no logos/text,
  no guns, flat solid green source sheets for chroma keying.

Palette: hair `#1A1E28`/`#3A4356` highlight; eyes `#4A2E22`; tunic
white `#F2F0FA`; trim/sash teal-blue `#14708C`–`#1E9BB8`; orbs
cyan-jade `#2EC4B6`; coat tails purple `#4B1E78`; pants `#2A2320`;
skin `#F8E3D4`.

## Canvas and anchors (256×256)

Floor 128,256; standing height ~209px (frames 1/19); held/swing
ponytail grip top y=4; wall grip x=24 (bbox left 8); ceiling grip
128,8 (both hands overhead, top y=6, grip centre x=128);
windowsill seat 128,168 (measured seat line of 30–33, aligned via
per-frame seat offsets in `src/process_frames.py`); pull-up
top-right. `hanami-pet.json` in ZIP: grabWall/climbWall x=24,
grabCeiling/climbCeiling 128,8, jump=22, sitDangle 30–33 @128,168,
sleep=45, wave=29, fidgets 40/41/42/46.

## 46-frame plan

1 stand; 2–3 walk; 4 fall; 5–6 resist held by ponytail; 7–10 swing
pendulum; 11 front sit; 12–14 wall climb; 15 wall look-down; 16 wall
slide; 17 push-off leap; 18 squash land; 19 recover; 20 creep; 21
sprawl sleep; 22 jump + orb swirl; 23–25 ceiling hang leg-swing;
26 sit look-up; 27 sit grumpy; 28 sit leg-swing; 29 sit wave; 30–33
side-profile windowsill dangle phases; 34 orb trot; 35 orb
slipping; 36 pull-up hang; 37 climb-reach; 38 splat; 39 on-back;
40 stretch-yawn; 41 shake; 42 run crouch; 43 dash stride + orb;
44 head-tilt; 45 curled sleep; 46 wake stretch.

## Status / QA (2026-12-22)

- [x] Master reference, all 46 frames, contact sheets, previews,
  `dist/Sage-Chibi.zip`, `pack.json`, bundle staged + uploaded
- [ ] Owner final approval; catalogue/release (owner publishes)

Identity held across all 46: long black ponytail, white/teal tunic,
sash bow, hip orbs, purple coat tails; no extra limbs/logos. Green
fringe measured 0px in every frame. Processing is one script
(`src/process_frames.py`, mirrors the jett-chibi pipeline) instead of
five per-sheet scripts; sheet 1–10 arrived as 4+6 figures and is
ordered by row band. Drawn wall/ceiling lines in the sheets were
dropped/cleared in processing.

Quirks: walk 2/3 near-identical stride; held/swing 5–10 ponytail is
cut flat at the top edge (reads as hair extending out of frame to the
grabbing hand); swing phases differ mainly by processing rotation;
wall slide 16 is tall (250px, ponytail streaming up); push-off 17
faces right (leaping away from the wall); ceiling swing 24/25 both
swing legs left, subtle phase difference; sits 26–28 ~150px tall
(smaller than sit 11/29, sheet scale); orb trot 34 holds the orb in
one hand; dash 43 capped to 252px wide; curled sleep 45 ponytail
wraps around her like a blanket.

Validation: `validate_pack.py --full` OK (46 frames, 256×256,
climb/ceiling/sit/sleep, custom mapping warning). ZIP 2,068,952
bytes, sha256
`7368f483a7833adc5d96966355dbf2c7140d12e9cd5fbb2fd4a86ca32fb7942f`.
