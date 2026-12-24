# Pikachu — character bible

Slug: `pikachu`. Quadruped-leaning pack (cat-pipeline style, like
`omen-cat`). Fan-work pack: Pokemon and Pikachu belong to Nintendo /
Creatures Inc. / GAME FREAK inc. Rights metadata is in `pack.json`
(fan-work-policy basis); not affiliated with or endorsed by them.

`src/pikachu-outfit-reference.jpg` (and the staged `.png`) is a
third-party official-artwork reference used only to lock the design.
NEVER publish it; it is excluded from the bundle and the ZIP.
`src/` is working material, not published pack content.

## Locked design

- **Species/build:** chubby Pikachu, quadruped-leaning: mostly on all
  fours / low stance facing left, but upright sitting poses are natural
  (shime11, 26–29 sit upright like the anime). No clothing, no hat.
- **Body:** bright yellow, round chubby torso, small arms with tiny
  fingers, big hind feet with toe lines.
- **Ears:** two long pointed ears, yellow with black tips (top third).
  Always both visible unless a pose flops them (held/fall/sleep).
- **Face:** black round eyes with white highlight, tiny nose/mouth,
  red circular cheek pouches on both cheeks (one visible in profile).
- **Back:** two brown stripes across the back.
- **Tail:** one lightning-bolt tail, yellow with brown base, zigzag
  shape. Never two tails, never cropped.
- **Effects:** cheek sparks / Thunderbolt arcs are solid yellow-white
  lightning only. No green props or effects anywhere (chroma key).
- **Style:** clean anime cel shading, thin dark outlines. No text, no
  logos, no watermark, no scenery, no floor shadows in frames.

## Palette

| Element | Colour |
| --- | --- |
| Body | bright yellow `#F8D030`–`#FFDF4D` |
| Ear tips | black `#1A1A1A` |
| Cheek pouches | red `#E3350D`–`#F0503C` |
| Back stripes / tail base | brown `#A06A2C`–`#8B5A1E` |
| Eyes | black with white highlight |
| Sparks | yellow-white `#FFF3A0` core, `#FFC800` edge |

## Canvas and anchors (256×256)

- floor/stand/walk/sit/sprawl: **128,256** (feet/body base at bottom).
- Standing height ~209px in-canvas (ears included), uniform scale.
- `hanami-pet.json` declares `"scale": 0.75` (like omen-cat's scale
  field) so Hanami renders it smaller than humanoids once pack scale
  is honoured; current Hanami ignores it.
- Held/swing 5–10: grip point (scruff of neck / top of head between
  the ears stretched up to the grip) at **128,12** in all six frames.
  Swing 7/9 body LEFT of grip, 8/10 RIGHT, 9/10 biggest tilt.
- Wall 12–16: paws gripping left edge, bbox left x=8, anchor x=24.
- Ceiling 23–25: hanging by both front paws overhead, grip centred
  x=128, paws top y=6, anchor 128,8; tail dangling.
- Windowsill 30–33: side-profile sit facing left, seat line y=168
  aligned in all four; tail hanging below seat line is fine if
  consistent.
- sleep=45, wave=29, fidgets 40/41/42/46, jump=22, sitDangle 30–33.

## 46-frame plan

| Frame(s) | Pose | Notes |
| --- | --- | --- |
| 1 | stand | All fours facing left, cheek sparkles. |
| 2–3 | walk | Trot cycle phases, tail bobbing. |
| 4 | fall | Legs splayed, ears up, alarmed. |
| 5–6 | resist | Held by scruff/top of head, dangling, kicking, cheek sparks, two phases. |
| 7–10 | swing | Derived by rotating pose 6 (7/9 left, 8/10 right, 9/10 biggest). |
| 11 | sit | Upright front sit, happy. |
| 12–14 | wall climb | Clinging to left wall with paws, three phases. |
| 15–17 | wall extras | Hold look down; slide; push-off leap. |
| 18–19 | land | Squash land; recover stand. |
| 20–21 | creep/sprawl | Low creep; sprawl sleep face-down. |
| 22 | jump | Leap with Thunderbolt lightning arcs (yellow/white). |
| 23–25 | ceiling | Front paws overhead grip, body dangling, legs swing L/centre/R, tail dangling. |
| 26–29 | sit extras | Look up; grumpy puffed cheeks; leg-swing; wave. |
| 30–33 | windowsill | Side-profile sit, seat y=168: look down / leg swing / paw lift / settle. |
| 34–35 | carry | Trot carrying red-and-white Poke Ball overhead; ball slipping. |
| 36–37 | pull-up | Hang from top-right; climb reach up-right. |
| 38–39 | splat/back | Face-down splat; on back, paws up. |
| 40–43 | stretch/shake/crouch/dash | Stretch-yawn; shake with sparks; run crouch; Quick Attack dash, white/yellow speed trail streaming right. |
| 44–46 | charge/sleep/wake | Cheek-rub charging with big sparks; curled sleep, tail wrapped, hugging ketchup bottle if readable; wake stretch. |

## Status / QA

- [x] Master reference (`src/master-reference.png`)
- [x] Pose sheets shime1–10, 11–19, 20–28, 29–37, 38–46
- [x] 46 frames processed, contact sheet visually checked
- [x] ZIP built + `tools/validate_pack.py --full` passes
- [x] Bundle staged, dry-run publish, uploaded to queue UI

QA notes (2026-12-22): identity holds across all 46 — black ear tips,
red cheeks, two back stripes, one lightning tail, no extra limbs, zero
green-fringe pixels. Grip (128,12) in all held/swing 5–10; swing 7/9
body left, 8/10 right, 9/10 biggest tilt (gentler −9/+9/−15/+15°
because the long tail sweeps wide). Windowsill seat line y=168 aligned
in 30–33 (drawn seat line cleared in processing); ceiling grip centred
x=128, paws top y=6. `dist/Pikachu.zip` 1,744,232 bytes, sha256
55471992a65a4b8a38a38108c1ea2ac6d9d66f0617be94cbc52969c2d3201f22,
`validate_pack.py --full` OK (46 frames, 256×256, climb/ceiling/sit/
sleep). Quirks: stand bbox 199px tall (quadruped width caps scale;
upright sit is 209px) and its cheek sparkles are barely visible;
swing 8/10 slightly smaller than 7/9 (tail-sweep fit); 17 push-off
smaller (wide stretch), 18/19 sleepy eyes-closed; 24 ceiling tail
swings far left; 26 look-up subtle vs 11; 31 windowsill hind foot
rests on the seat instead of dangling; 35 Poke Ball detached at the
left edge; 39 on-back is diagonal; 43 Quick Attack trail and tail tip
clip the right edge (intended).

## v1.0.1 walk-phase fix (2026-12-23)

shime2/shime3 regenerated as a matched pair (`src/pose-fix-walk-shime2-3.webp`,
processed by `src/process_frames_walkfix2.py`; old frames backed up as
`src/frames/shime{2,3}-pre-walkfix2.png`). Opposite diagonal trot phases:
shime2 front-near + back-far forward, front-far + back-near back (ears swept
back); shime3 opposite diagonal (ears upright, tail tilted further right).
Far limbs darker golden-orange so the diagonal reads at thumbnail size.
Same visible height as shime1 (199px), centre-x 128, baseline y=256,
scale 0.75 kept. ZIP 1,741,088 bytes, sha256
417c647cab79baae355805b82cdbebc06ffc5f2171ede7a23e29b9595a2670dd,
`validate_pack.py --full` passes.
