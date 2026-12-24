# Killjoy Chibi — character bible

Slug: `killjoy-chibi`. Third pack from the owner-confirmed queue
(`docs/PACK-QUEUE.md`, 2026-12-22), built full-pipeline with no stage
gates by the queue worker. Fan-work pack: Killjoy and Valorant belong
to Riot Games; `pack.json` carries author/character/rights/licence/
attribution metadata. Awaiting owner final approval in the Shimeji
Pack Queue space before publishing.

`src/killjoy-outfit-reference.jpg` is third-party promotional art used
only as a generation reference — **never publish it** (exclude from
bundles). `src/` is working material, not release content.

## Locked design

Humanoid chibi Killjoy. No cat ears/tail/whiskers/paws, no gun.

- Proportions: oversized head ~55% of height, tiny body, stubby limbs.
- Hair: long straight dark brown-black, past the shoulders, side
  strands framing the face.
- Face: light-medium skin, big readable brown eyes behind round black
  glasses, small confident mouth; expressions allowed (grumpy 27,
  spiral dizzy eyes 18/19/38/39/41, yawn 40/46, closed-eye sleep
  21/45). Glasses are missing in stretch-yawn 40 only.
- Outfit: deep teal-blue beanie with small grey rectangular patch
  (kept blue-leaning teal, not her usual green, so the green chroma
  key/despill does not eat it), bright yellow oversized puffer jacket
  with high collar and purple plus-sign patches on the upper sleeves,
  grey shirt, dark belt with hanging yellow strap, black ripped
  skinny pants, thigh strap/pouch, chunky grey sneakers with teal-blue
  accents (also shifted from green for keying).
- Extras (queue note: turret/alarmbot): round yellow alarmbot carried
  overhead in trot 34 and slipping in 35; small grey/orange turret with
  yellow angry dome trotting beside her in dash 43; solid purple
  nanotech swirl in jump 22, purple trail in dash 43, pale purple
  motion arcs in shake 41.
- Held/swing 5–10: grabbed by the beanie, which stretches into a tall
  cone above her head.
- Style: clean anime cel shading, thin dark outlines, no logos/text,
  no guns, flat solid green source sheets for chroma keying.

Palette: hair `#241A16`/`#4A3428` highlight; eyes `#5A3A26`; beanie
teal-blue `#14586E`–`#1E7A94`; jacket yellow `#F5B81E`–`#FFD23E`;
plus patches purple `#B04FD8`; pants `#1E1B1A`; sneakers grey
`#8A939C` with teal `#1E8CA8`; skin `#F2C9A8`.

## Canvas and anchors (256×256)

Floor 128,256; standing height ~205px (frame 1; recover 19 and
head-tilt 44 ~208–209px); held/swing beanie-cone grip top y=4; wall
grip x=24 (bbox left 8); ceiling grip 128,8 (both hands overhead, top
y=6, measured grip centre x≈128 in 23–25); windowsill seat 128,168
(measured seat line of 30–33, aligned via per-frame seat offsets in
`src/process_frames.py`); pull-up top area (grip x≈181 in 36, see
quirks). `hanami-pet.json` in ZIP: grabWall/climbWall x=24,
grabCeiling/climbCeiling 128,8, jump=22, sitDangle 30–33 @128,168,
sleep=45, wave=29, fidgets 40/41/42/46.

## 46-frame plan

1 stand; 2–3 walk; 4 fall; 5–6 resist held by beanie; 7–10 swing
pendulum; 11 front sit; 12–14 wall climb; 15 wall look-down; 16 wall
slide; 17 push-off leap; 18 squash land; 19 recover; 20 creep; 21
sprawl sleep; 22 jump + purple swirl; 23–25 ceiling hang leg-swing;
26 sit look-up; 27 sit grumpy; 28 sit leg-swing; 29 sit wave; 30–33
side-profile windowsill dangle phases; 34 alarmbot trot; 35 alarmbot
slipping; 36 pull-up hang; 37 climb-reach; 38 splat; 39 on-back; 40
stretch-yawn; 41 shake; 42 run crouch; 43 dash stride + turret; 44
head-tilt; 45 curled sleep; 46 wake stretch.

## Status / QA (2026-12-22)

- [x] Master reference, all 46 frames, contact sheets, previews,
  `dist/Killjoy-Chibi.zip`, `pack.json`, bundle staged + uploaded
- [ ] Owner final approval; catalogue/release (owner publishes)

Identity held across all 46: teal beanie, round glasses (except 40),
yellow puffer with purple plus patches, ripped black pants; no extra
limbs/logos. Green fringe measured 0px in every frame. Processing is
one script (`src/process_frames.py`, mirrors the sage-chibi pipeline);
sheet 1–10 is a 5×2 grid, the rest 3×3, assigned by centroid cell so
detached swirls/arcs/turret stay with their pose.

Quirks: held/swing 5–10 beanie cone
is very tall (gnome-like, body smaller in swing frames 7/9 which are
height-capped); push-off 17 faces right (leaping away from the wall);
sits 26–28 ~151–175px tall (smaller than sit 11/29, sheet scale);
windowsill 33 legs tucked under the seat rather than swung back;
alarmbot trot 34 beanie mostly hidden behind the bot, stride reads as
a leap; pull-up 36 grips top-centre (x≈181) rather than top-right;
splat 38 reads side-lying with small motion squiggles; stretch-yawn
40 glasses missing; shake 41 spiral dizzy eyes; dash 43 purple trail
spiky/flame-like, reaches near the right edge.

Validation: `validate_pack.py --full` OK (46 frames, 256×256,
climb/ceiling/sit/sleep, custom mapping warning). ZIP 2,012,821
bytes, sha256
`314702c6ba72f308ddd00c242fdd6ea14ce2bcd062bc72d0ddc6ed522b5a35fc`.

Walk fix 2026-12-23 (v1.0.2): shime2/3 redrawn strict left-profile
opposite phases (2: near arm back/far arm forward, near leg forward;
3: near arm forward/far arm back, near leg trailing, far leg forward
darkened x0.70 in processing) via `src/process_walkfix.py` from
`src/pose-fix-shime2-3-walk.webp`; old frames
`shime{2,3}-pre-walkfix.png`. Height 202px = shime1, centre-x ~128,
baseline y=256, fringe 0. ZIP 1,995,760 bytes, sha256
`8d29e0bbc0ab0541599c4d4ea3b7496bfef4660134de2a30cf7c8a79fb792cf7`,
validate --full OK.
