# Jett Chibi — character bible

Slug: `jett-chibi`. First pack from the owner-confirmed queue
(`docs/PACK-QUEUE.md`, 2026-12-22), built full-pipeline with no stage
gates. Fan-work pack: Jett and Valorant belong to Riot Games;
`pack.json` carries author/character/rights/licence/attribution
metadata. Awaiting owner final approval before bundle staging/push.

`src/jett-outfit-reference.jpg` is third-party promotional art used
only as a generation reference — **never publish it** (exclude from
bundles). `src/` is working material, not release content.

## Locked design

Humanoid chibi Jett. No cat ears/tail/whiskers/paws.

- Proportions: oversized head ~55% of height, tiny body, stubby limbs.
- Hair: white, high spiky ponytail/topknot with dark tie, loose strands
  and long side bangs framing the face.
- Face: light skin, big readable blue eyes, small mouth, expressions
  allowed (grumpy 27, yawn 40/46, closed-eye sleep 21/45).
- Outfit: teal-blue cropped sleeveless jacket, high collar, white
  wind/cloud swirl motif, white sash tail at waist, dark navy baggy
  pants, belt with kunai sheaths, fingerless gloves, chunky grey-blue
  sneakers with glowing cyan soles.
- Extras: kunai in carry/dash frames (34 fan overhead, 35 slipping,
  43 dash), solid pale-cyan wind swirls in jump/dash (22, 42, 43).
- Style: clean anime cel shading, thin dark outlines, no logos/text,
  no guns, flat solid green source sheets for chroma keying.

Palette: hair `#F4F7FA`/`#C9D6E8` shadow; eyes `#2E9BE6`; jacket teal
`#1E7A8C`–`#35A7B8`; sash white; pants navy `#232C44`; soles cyan
`#4FE3E8`; skin `#F6D9C4`.

## Canvas and anchors (256×256)

Floor 128,256; standing height ~209px; held/swing grip top y=4;
wall grip x=24 (bbox left 8); ceiling grip 128,8 (hands y=6, grip
centre x≈127.5 in 23–25); windowsill seat 128,168 (measured belt line
of 30–33, tops all y=6); pull-up top-right. `hanami-pet.json` in ZIP:
grabWall/climbWall x=24, grabCeiling/climbCeiling 128,8, jump=22,
sitDangle 30–33 @128,168, sleep=45, wave=29, fidgets 40/41/42/46.

## 46-frame plan

1 stand; 2–3 walk; 4 fall; 5–6 resist held by hair-tie; 7–10 swing
pendulum; 11 front sit; 12–14 wall climb; 15 wall look-down; 16 wall
slide; 17 push-off leap; 18 squash land; 19 recover; 20 creep; 21
sprawl sleep; 22 jump + wind swirl; 23–25 ceiling hang leg-swing;
26 sit look-up; 27 sit grumpy; 28 sit leg-swing; 29 sit wave; 30–33
side-profile windowsill dangle phases; 34 kunai-fan trot; 35 kunai
slipping; 36 pull-up hang; 37 climb-reach; 38 splat; 39 on-back;
40 stretch-yawn; 41 shake; 42 run crouch; 43 dash stride + kunai;
44 head-tilt; 45 curled sleep; 46 wake stretch.

## Status / QA (2026-12-22)

- [x] Master reference, all 46 frames, contact sheets, previews,
  `dist/Jett-Chibi.zip`, `pack.json`
- [ ] Owner final approval; bundle staging; catalogue/release

Identity held across all 46: ponytail, blue eyes, teal jacket, sash,
cyan soles; no extra limbs/logos. Green fringe measured 0px in every
frame. Fixes: shime6 regenerated (disembodied grip arm in first
sheet); wall line artifacts in 12–16 cleared in processing; ceiling
grip re-centred by glove cluster; swing height-normalised.

Quirks: walk 2/3 similar stride (arm swing carries cycle); climb
12/13 subtle phase difference; sit 11 tall (208px, head+ponytail);
windowsill 30 reads semi-standing with one leg down, 33 seat ~7px
higher (posture); kunai fan 34 held in one visible hand; pull-up 36
three-quarter not pure profile; splat 38 cheek-turned; stretch 40
one arm bent over head; shake 41 hair fully loose, tie lost; run 42
low lunge; dash 43 kunai in each hand, swirl tips 1–2px from edge;
sleep 45 sash wraps like blanket, sheath hidden.

Validation: `validate_pack.py --full` OK (46 frames, 256×256,
climb/ceiling/sit/sleep, custom mapping warning). ZIP 2,222,760
bytes, sha256
`e672b61148cc43cf71b957d68476536c359d067187a998da9a3a41c8262da63c`.
`validate_catalog.py` currently reports jett-chibi missing from
catalogue — expected until publish step rebuilds it after approval.

## v1.0.1 walk-phase fix (2026-12-23)

Owner audit: old shime2/3 were near-identical same phase (near arm back,
far arm forward, same stride) — not contralateral. Regenerated matched
pair (`src/pose-fix-walk-shime{2,3}.webp`, processed by
`src/process_frames_walkfix2.py`; old frames backed up as
`src/frames/shime{2,3}-pre-walkfix2.png`). shime2 near leg + far arm
forward, far leg + near arm back (sash up); shime3 opposite (sash down);
far limbs darker shaded. Height 209px = shime1, centre-x 128, baseline
y=256. ZIP 2,218,341 bytes, sha256
6b6903bce297f29a8630a40fa0b00afbdc1721ff605a78e3362fc442485d57cd,
`validate_pack.py --full` passes.
