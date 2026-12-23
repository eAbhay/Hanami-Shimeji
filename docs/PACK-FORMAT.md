# Pack format

This is the format Hanami Shimeji publishes and Hanami imports. It is based on Hanami's current importer, not on the Muse Pack Maker's internal 16-pose export.

## Downloadable ZIP layout

Preferred layout:

```text
<Pack Name>.zip
└── img/
    └── <Pack Name>/
        ├── shime1.png
        ├── shime2.png
        ├── …
        ├── shime46.png
        └── hanami-pet.json        # optional custom animation/anchor map
```

Hanami also accepts Shimeji images in the ZIP root, `img/`, one folder deeper, or `img/<Name>/`. The layout above is the one to publish because it is also familiar to Shimeji-ee users.

## Frame rules

- Transparent PNGs only.
- Every frame in a pack has the same canvas size.
- Frames face **left** by default; Hanami mirrors them for right-facing movement.
- Classic canvas is 128×128. For detailed anime/game characters, 256×256 is the recommended publishing size; Hanami scales pets to a common on-screen height and accepts frames up to 1024×1024.
- Keep each PNG at or below 2 MB and the whole pack at or below 40 MB; Hanami rejects larger packs.
- Do not trim frames individually. Padding is part of the animation and anchor system.

## Required and recommended frames

Hanami's minimum import requirement is the frames needed to stand, walk, fall and be dragged. In the default Shimeji-ee numbering that is `shime1`–`shime10`.

A full-quality Hanami Shimeji pack should provide all 46 classic frames. The important groups are:

| Frames | Meaning |
| --- | --- |
| 1 | stand |
| 2–3 | walk cycle |
| 4 | fall |
| 5–6 | resist/struggle while held |
| 7–10 | swing while dragged |
| 11 | sit |
| 12–14 | grab/climb wall |
| 18–19 | bounce/land |
| 20–21 | creep/sprawl/sleep |
| 22 | jump |
| 23–25 | grab/climb ceiling |
| 26 | sit and look up |
| 30–33 | sit on edge / dangle legs |
| 34–46 | carry, pull-up, split and other classic extras |

Abilities in Hanami follow the frames: wall climbing needs 12–14, ceiling needs 23–25, sitting needs 11, sleeping/sprawling needs 21.

### Stand frame (shime1) direction rule

Hanami's walk cycle **alternates the stand frame with the walk frames**
(stand → walk → stand → walk), so shime1 is part of the walking
animation, not a separate portrait. shime1 must therefore be a
**side-profile stand facing the walking direction (left)**, with the
same scale, stance width and feet baseline as shime2/3, so the
alternation is seamless. A front-facing or three-quarter stand is a
defect: the pet visibly flickers/turns toward the viewer on every
step. (Found 2026-12-23 in neon/yoru/chamber.) Note Hanami also sizes the pet by shime1's
visible height, so keep that height consistent with the walk frames.

### Walk cycle (shime2/3) phase rule

Hanami plays walking as **1·2·1·3** looping, so shime2 and shime3
must be **unmistakably opposite phases** at thumbnail size — a
near-duplicate pair is a defect even if pixels differ. Biomechanics
are contralateral: within each frame the forward arm is on the
**opposite side** to the forward leg (left leg forward + right arm
forward, then right leg forward + left arm forward; quadrupeds:
opposite diagonal leg pairs). Same-side arm+leg forward ("pacing")
is a defect. Head **and** body stay side-profile facing left in all
of shime1/2/3. QA the combined 1|2|3 strip before final.
(Found 2026-12-23 across most packs incl. gekko/jett; first fix
attempt left near-duplicate phases — regenerate both frames as a
matched pair with exaggerated stride.)

### Leap-off frame (shime17) direction rule

Leap off must face **away from the wall** it was climbing — the
opposite direction to the wall frames (shime13/14 face left toward
the wall, so shime17 faces **right**, leaping off into the room).
A shime17 facing left (toward/through the wall) is a defect; a
horizontal flip fixes it. QA shime13|17 side by side before final.
(Found 2026-12-23 in 10 of 15 packs.)

### Swing frames (7–10) direction rule

Hanami shows the dragged swing as `[9, 7, 1, 8, 10]` — far left, left,
centre, right, far right (relative to the cursor). So the body must hang
on the **left** of the grip point in shime7 and shime9, and on the
**right** of the grip point in shime8 and shime10, while still facing
left. The far ends are shime9 (left) and shime10 (right): they get the
biggest pendulum tilt; shime7 and shime8 get the smaller tilt. (Do not
treat 7→10 as one left-to-right sequence — that puts the biggest tilts
on the wrong frames and makes left/right swing look the same.) The grip
point (scruff/cape knot) must sit at the **same coordinates in every
held frame** (5–10), at x = canvas centre near the top (128,16 on a
256 canvas), or the pet jumps under the cursor when the frame changes.

## Anchors

Anchors are the contact points Hanami places on floors, walls and ceilings.

For a 128×128 canvas, the classic anchors are:

- floor/stand/walk/sit/sprawl: **64,128** (bottom centre)
- ceiling hang/climb: **64,48** (hands grip the ceiling line)
- edge-sit/dangle: **64,112** (seat above the bottom edge, legs hang below)
- pull-up frames: **96,128**

Scale anchors proportionally for larger canvases, or provide `hanami-pet.json` with image-pixel anchors.

## `hanami-pet.json`

Optional. Use it when the pack's frame meanings or anchors differ from the default table. It sits next to the images and contains a `PetMapping`: named animations (`stand`, `walk`, `run`, `sit`, `sitLookUp`, `sprawl`, `sleep`, `fall`, `bounce`, `grabWall`, `climbWallUp`, `climbWallDown`, `grabCeiling`, `climbCeiling`, `resist`, `jump`, `sitDangle`, `wave`, `fidget1`–`fidget4`), each a list of poses with `frame`, `ticks`, `anchorX`, `anchorY`, `vx`, `vy`, optional `mirror` and `twin`, plus a five-frame `swing` list and `imagePixels`.

Hanami reads `hanami-pet.json` first, then a pack's `conf/actions.xml`, then the default Shimeji-ee numbering. Published packs should not rely on `behaviors.xml`; Hanami does not run pack behaviour scripts.

### Pack size

Hanami sizes a pet by the **visible height of its stand frame**
(`PetSize.TargetHeight` = 100 px on screen at 100% size), not by canvas
size — so shrinking frame content inside the canvas does **not** make
the pet smaller in Hanami; it is normalised back. A pack that should
display smaller than a humanoid (e.g. a cat at 40%) declares
`"scale": 0.4` in `hanami-pet.json`. Current Hanami ignores unknown
fields, so this takes effect once Hanami reads a pack scale factor;
until then the declared value documents intent and other Shimeji apps
see the smaller in-canvas art.

## Catalogue metadata

Every published pack also has metadata in `packs/<slug>/pack.json`, validated by `schemas/pack.schema.json`. Metadata is not inside the downloadable ZIP unless a future Hanami version chooses to read it; it drives the website, credits, search, compatibility badges and download checksum.
