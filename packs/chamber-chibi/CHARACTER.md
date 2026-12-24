# Chamber Chibi — character bible

Slug: `chamber-chibi`. Fifth pack from the owner-confirmed queue
(`docs/PACK-QUEUE.md`, 2026-12-22), built full-pipeline with no stage
gates by the queue worker. Fan-work pack: Chamber and Valorant belong
to Riot Games; `pack.json` carries author/character/rights/licence/
attribution metadata. Awaiting owner final approval in the Shimeji
Pack Queue space before publishing.

`src/chamber-outfit-reference.webp` is third-party promotional art used
only as a generation reference — **never publish it** (exclude from
bundles). `src/` is working material, not release content.

## Locked design

Humanoid chibi Chamber. No cat ears/tail/whiskers/paws. Gun only in
held/swing 5–10 (revision below).

- Proportions: oversized head ~55% of height, tiny body, stubby limbs.
- Hair: slicked-back light-brown with shaved sides, gold circuit
  marking on one temple.
- Face: light skin, neat trimmed beard/goatee, black rectangular
  glasses, confident smirk, small earpiece; expressions allowed
  (grumpy 5–10/27, spiral dizzy eyes 18/19/38/39, yawn 40/46,
  closed-eye sleep 21/45).
- Outfit: white dress shirt with rolled sleeves, black waistcoat with
  gold trim and gold bullet-shaped buttons, dark tie with orange-purple
  geometric accent, black trousers, brown-black dress shoes, gold arm
  markings/tattoos on one forearm, gold wristwatch.
- Extras: gold Rendezvous teleport anchor carried overhead in trot 34
  and slipping in 35, solid gold teleport trail in dash 43, small gold
  card/swirl in jump 22, pale gold motion arcs in shake 41.
- Held/swing 5–10 (owner revision 2026-12-22, replacing collar-hang):
  NOT hanging from the mouse — he aims his long golden Tour De Force
  sniper rifle up at the cursor, muzzle tip pinned at grip (128,10)
  in all of 5–10, both hands on the rifle, body below. 5 legs dangling
  together, 6 legs kicked apart. Swing: right frames 8/10 rotate the
  shime5 pose about the muzzle tip (+6/+16°); left frames 7/9 use a
  dedicated left-side aim pose (head/torso/legs left of grip, rifle
  angled up-right to the muzzle, face three-quarter left/up) rotated
  +12° (7, small tilt) / +2° (9, far left, biggest tilt, still a
  readable aim). Head AND torso hang left of grip in 7/9, right in
  8/10, barrel always pointing at the grip point. (Rotating shime5
  alone for 7/9 was wrong: its head stayed right of the grip.)
- Idle card flex (same revision): shime1 stand presents a shiny gold
  Trademark-style card with sparkles, hand on hip, smug; shime44 card
  flexed beside his face, hand in pocket. Both 209px, feet y=256.
- Style: clean anime cel shading, thin dark outlines, no logos/text,
  flat solid green source sheets for chroma keying.

Palette: hair `#6B4A2F`–`#8A6238`; glasses/waistcoat `#1C1E26` with
gold trim `#C9A227`; shirt `#F4F2EC`; tie dark with orange `#E8762C` /
purple `#6B3FA0` accent; trousers `#23242A`; shoes `#4A3220`; skin
`#F0C8A4`; gold extras `#D9A82E`.

## Canvas and anchors (256×256)

Floor 128,256; standing height ~209px; held/swing muzzle-tip grip
(128,10) in all of 5–10; wall grip x=24 (bbox left 8); ceiling grip 128,8 (both hands
overhead, top y=6); windowsill seat 128,168 (aligned via per-frame
seat offsets in `src/process_frames.py`); pull-up top-right.
`hanami-pet.json` in ZIP: grabWall/climbWall x=24,
grabCeiling/climbCeiling 128,8, jump=22, sitDangle 30–33 @128,168,
sleep=45, wave=29, fidgets 40/41/42/46.

## 46-frame plan

1 stand flexing gold card; 2–3 walk; 4 fall; 5–6 resist aiming
sniper at cursor; 7–10 swing pendulum about muzzle tip; 11 front sit; 12–14 wall climb; 15 wall look-down; 16 wall
slide; 17 push-off leap; 18 squash land; 19 recover; 20 creep; 21
sprawl sleep; 22 jump + gold card/swirl; 23–25 ceiling hang
leg-swing; 26 sit look-up; 27 sit grumpy; 28 sit leg-swing; 29 sit
wave; 30–33 side-profile windowsill dangle phases; 34 gold-anchor
trot; 35 anchor slipping; 36 pull-up hang; 37 climb-reach; 38 splat;
39 on-back; 40 stretch-yawn; 41 shake; 42 run crouch; 43 dash stride +
gold trail; 44 gold-card flex by face; 45 curled sleep; 46 wake stretch.

## Status / QA (2026-12-22)

- [x] Master reference, all 46 frames, contact sheets, previews,
  `dist/Chamber-Chibi.zip`, `pack.json`, bundle staged + uploaded
- [ ] Owner final approval; catalogue/release (owner publishes)

Identity held across all 46: slicked light-brown hair, goatee, black
glasses, gold temple marking, white shirt, black waistcoat with gold
buttons, dark tie; no extra limbs/logos. Green fringe measured 0px in
every frame. Processing is one script (`src/process_frames.py`, mirrors
the reyna-chibi pipeline); sheet 1–10 is a 5×2 grid, the rest 3×3 with
main bodies assigned by row/x order (generated centres drift) and
detached gold extras assigned to the nearest body. Sheet 29–37
generated one extra duplicate windowsill sit, dropped in processing.
(Original swing derivation from pose-7 raw was superseded by the
2026-12-22 sniper revision below.)

Revision 2026-12-22 (v1.0.1): frames 1, 5–10, 44 regenerated via
`src/process_revision.py` from `pose-sheet-revision-card-sniper.webp`
(idles; its small-bodied aim poses superseded),
`pose-sheet-revision-sniper.webp` (5/6 aim poses, base for 8/10) and
`pose-sheet-revision-sniper-left.webp` (single left-side aim pose,
base for 7/9). **Do not re-run `src/process_frames.py` after the
revision** — it restores the old collar-hang/stand; full rebuild
order is process_frames.py, then process_revision.py, then
build_pack.py. Swing head/torso x-ranges (non-gold pixels, y50–140 /
y140–200, rifle excluded): 7 head x19–117, torso x25–110; 9 head
x2–109, torso x13–83 (both fully left of grip x=128); 8 head x134–237,
torso x137–202; 10 head x142–249, torso x173–233 (both fully right).
Muzzle tip at (128,10) in 5–10, green fringe 0px. Frames 1/44/5/6
unchanged by the swing-direction fix.

Quirks: walk 2/3 near-identical stride; sniper muzzle has a thin
double-prong/bipod-like tip in 5/6/8/10 (single tip in 7/9, whose
barrel is longer/thinner and body slightly smaller/lower than the
right-side frames); card balances on a fingertip rather than
between two fingers (1/44); aim head looks along the rifle rather than
fully up the scope; swing far-left 9 hair reaches x=2 (2px margin, not
cropped); wall climb 12–16 hands flat-palmed rather than gripping, feet
not pressed to wall; push-off 17 faces right (leaping away from the
wall); dizzy spirals 18/19 are large; jump 22 gold card is large;
ceiling 23–25 one arm dominates (second hand behind head), 23 hangs
full canvas height; sits 26–28 ~158–164px tall (smaller than sit
11/29, sheet scale); windowsill 30/33 near-identical, 31/32 legs
forward rather than swung back; anchor trot 34 one-handed with greenish
glow ring keyed mostly out; pull-up 36/climb-reach 37 hands cropped at
top; shake 41 head motion-blurred with thin arcs; dash 43 gold trail
clips at right canvas edge (keeps character at sheet scale).

Validation: `validate_pack.py --full` OK (46 frames, 256×256,
climb/ceiling/sit/sleep, custom mapping warning). v1.0.1 ZIP
1,786,776 bytes, sha256
`eea0548b9d7ffa46c65142b178c08e7a66bbef0c542a3080d52e6ceaadb56875`.

Walk fix 2026-12-23 (v1.0.3): shime3 duplicated shime2's stride phase;
redrawn opposite phase (camera-side tattoo arm forward, far leg forward,
far arm back, camera-side leg toe-off back; strict side profile facing
left, bbox 80,47–176,256 matching shime2, fringe 0px) from
`src/pose-fix-shime3-walk.webp` via `src/process_walkfix.py`. Old frame
backed up as `src/frames/shime3-pre-walkfix.png`. Rebuild order now
process_frames.py → process_revision.py → process_walkfix.py →
build_pack.py. ZIP 1,771,630 bytes, sha256
`f7e4fee7220b591aad16d68f38a704d702887a82a68b8a9749d3a355ac475600`.
