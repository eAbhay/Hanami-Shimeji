# Reyna Chibi — character bible

Slug: `reyna-chibi`. Fourth pack from the owner-confirmed queue
(`docs/PACK-QUEUE.md`, 2026-12-22), built full-pipeline with no stage
gates by the queue worker. Fan-work pack: Reyna and Valorant belong
to Riot Games; `pack.json` carries author/character/rights/licence/
attribution metadata. Awaiting owner final approval in the Shimeji
Pack Queue space before publishing.

`src/reyna-outfit-reference.jpg` is third-party promotional art used
only as a generation reference — **never publish it** (exclude from
bundles). `src/` is working material, not release content.

## Locked design

Humanoid chibi Reyna. No cat ears/tail/whiskers/paws, no gun.

- Proportions: oversized head ~55% of height, tiny modest body,
  stubby limbs.
- Hair: slicked-back dark navy-black with long magenta-purple
  strands falling behind the shoulders.
- Face: light skin, big readable purple eyes, gold hoop earrings,
  confident small smirk; expressions allowed (grumpy 5–10/27, spiral
  dizzy eyes 18/19/38/39/41, yawn 40/46, closed-eye sleep 21/45).
- Outfit: black choker with gold ring, sleeveless dark purple/black
  armored top with glowing magenta chest gem, gold diamond waist
  studs, two black belts with gold trim and pink buckle lights,
  black shorts, purple armored thigh-high boots with gold toe
  guards and glowing pink triangle lights, one bare arm with black
  tattoo lines, other arm in a dark sleeve.
- Extras: solid magenta soul-energy swirl in jump 22, round magenta
  soul orb carried overhead in trot 34 and slipping in 35, solid
  magenta dash trail 43, pale magenta motion arcs in shake 41.
- Fall 4 (revision 2026-12-22, owner request): invincible/Dismiss
  state — glowing translucent purple-magenta spectral form (lavender
  skin, violet hair/outfit, magenta eyes/gem, ethereal wisps trailing
  from hair/arms/boots, legs dissolving into wisps), calm smirk,
  floating down upright; alpha reduced to 90% in processing so she is
  genuinely translucent. Clearly spectral vs the solid normal frames.
- Held/swing 5–10 (revision 2026-12-22, owner request): NOT held by
  her hair (no hair spike). She flies/hovers while sucking soul aura
  from the mouse pointer: a solid magenta stream of ribbons/wisps/orbs
  flows from the grip point (128,8) down into her raised clawed hand
  and chest gem. 5 = gentle one-handed pull, upright dangling legs;
  6 = intense two-handed vortex, leaning back, hair blown up;
  8/10 = dynamic flying pose (body right of grip, hair trailing
  right, face left) rotated about the aura tip/grip, 10 biggest
  tilt; 7/9 = separate left-side flying pose
  (`src/pose-sheet-swing-left.webp`): body left of grip, clawing
  up-right toward the aura tip at (128,8), hair trailing left/down,
  face in left profile; 9 near as-drawn (biggest left tilt), 7
  rotated 12° further toward centre (smaller tilt). The right-side
  pose must not be rotated into 7/9 — its hair streams right across
  the grip line.
- Style: clean anime cel shading, thin dark outlines, no logos/text,
  no guns, flat solid green source sheets for chroma keying.

Palette: hair `#232038`–`#3A2A5E` with magenta `#B01E8E`–`#E83EC0`
strands; eyes `#8B2FC9`; top purple `#4A3568`–`#6B4A96`; chest gem
`#FF3ED8`; belts `#1E1B1A` with gold `#C9A227`; boots purple
`#4A3568` with gold toe guards; skin `#F2C9A8`.

## Canvas and anchors (256×256)

Floor 128,256; standing height ~209px; held/swing aura-stream tip
(grip) at 128,8 in all of 5–10; fall 4 spectral height 212px,
bottom y=250; wall grip x=24 (bbox left 8); ceiling grip 128,8 (both hands
overhead, top y=6); windowsill seat 128,168 (aligned via per-frame
seat offsets in `src/process_frames.py`); pull-up top-right.
`hanami-pet.json` in ZIP: grabWall/climbWall x=24,
grabCeiling/climbCeiling 128,8, jump=22, sitDangle 30–33 @128,168,
sleep=45, wave=29, fidgets 40/41/42/46.

## 46-frame plan

1 stand; 2–3 walk; 4 spectral invincible fall; 5–6 hovering
sucking soul aura from cursor (gentle/intense); 7–10 flying swing
while sucking aura; 11 front sit; 12–14 wall climb; 15 wall look-down; 16 wall
slide; 17 push-off leap; 18 squash land; 19 recover; 20 creep; 21
sprawl sleep; 22 jump + magenta soul swirl; 23–25 ceiling hang
leg-swing; 26 sit look-up; 27 sit grumpy; 28 sit leg-swing; 29 sit
wave; 30–33 side-profile windowsill dangle phases; 34 soul-orb trot;
35 orb slipping; 36 pull-up hang; 37 climb-reach; 38 splat; 39
on-back; 40 stretch-yawn; 41 shake; 42 run crouch; 43 dash stride +
magenta trail; 44 head-tilt; 45 curled sleep; 46 wake stretch.

## Status / QA (2026-12-22)

- [x] Master reference, all 46 frames, contact sheets, previews,
  `dist/Reyna-Chibi.zip`, `pack.json`, bundle staged + uploaded
- [ ] Owner final approval; catalogue/release (owner publishes)

Identity held across all 46: slicked dark hair with magenta strands,
purple eyes, gold hoops, choker, magenta chest gem, purple armored
boots; no extra limbs/logos. Green fringe measured 0px in every
frame. Processing is one script (`src/process_frames.py`, mirrors the
killjoy-chibi pipeline); sheet 1–10 is a 5×2 grid, the rest 3×3,
assigned by centroid cell so detached orb/swirl/trail/arcs stay with
their pose.

Quirks: walk 2/3 near-identical stride; held/swing body ~150px
(similar to the old hair-hang body, smaller than stand 209px because
the aura stream takes the top ~80px) and swing body a touch smaller
again (208px tip-to-feet vs 226px for 5/6, so far tilts don't clip);
5's aura stream is thinner than 6–10's; 7/9 use a different pose
from 8/10 (strict left-profile face, one eye, more upright body,
head higher, shorter/thinner aura whose flame bulges right of the
grip below the tip, raised arm crossing the grip line as she claws
up-right) vs 8/10 three-quarter face and horizontal flying body;
fall 4 floats upright rather
than tumbling; wall climb 12/13 near-identical, hands flat-palmed rather
than gripping; wall look-down 15 face partly obscured by arm;
push-off 17 faces right (leaping away from the wall); dizzy spirals
18/19/38/39/41 are large magenta; creep 20 has unrequested magenta
energy at the hands; jump 22 swirl large with green gaps keyed out;
sits 26–28 ~185–193px tall (smaller than sit 11/29, sheet scale);
windowsill 31 legs straight forward, 33 legs forward-down rather
than swung back; soul-orb trot 34 orb held one-handed with soft glow
edge; pull-up 36 front-facing with spread hands (drawn bar line
cleared in processing), placed top-right; climb-reach 37 grip
top-centre; shake 41 motion arcs large saturated magenta; head-tilt
44 narrower with crossed legs.

Revision 2026-12-22 (v1.0.1): frames 4–10 regenerated per owner
change request from `src/pose-sheet-revision-fall-held.webp` (2×2
green sheet, master reference locked) via `src/process_revision.py`.
Swing-direction fix same day: 7/9 regenerated from the dedicated
left-side pose `src/pose-sheet-swing-left.webp` (see Held/swing
above); 4/5/6/8/10 unchanged byte-for-byte. **That script is the
reproducible path for frames 4–10** — re-running
`src/process_frames.py` would overwrite the revision with the old
fall/hair-hang frames, so re-run `process_revision.py` after it if
ever needed. Green fringe 0px in all revised frames; grip (128,8)
opaque (on the aura flame) in all of 5–10. Side proof by body, not
aura centroid — face-skin x-range / torso-band median x: 7 =
97–123 / 111 (left), 9 = 76–103 / 87 (left), 8 = 137–166 / 166
(right), 10 = 163–190 / 193 (right).

Validation: `validate_pack.py --full` OK (46 frames, 256×256,
climb/ceiling/sit/sleep, custom mapping warning). ZIP 2,129,610
bytes, sha256
`afc7236c3bffb9099a9e6f2e683a581b4f6b9e23daac4d5acb9bfe4b19558c7c`.
