# Handover — Hanami per-pack scale support (for Claude Code, in the Hanami repo)

Date: 2026-12-22. Owner: Abhay. Companion repo: `eAbhay/Hanami-Shimeji` (pack catalogue; see its `docs/PACK-FORMAT.md`, "Pack size" section).

## Why

The Omen Cat pack (`omen-cat` v1.0.1) is a cat among humanoid Shimeji. Owner wants it rendered at **40% of the normal pet size** on screen. Today that is impossible from the pack side:

- `src/Hanami.App/Core/Pets/PetSize.cs` normalises every pet by its stand-frame **visible height** to `TargetHeight = 100px` (`ScaleFor`, clamp 0.25–3; measured in `PetPack.cs` Add/EnsureStandHeight, applied in `PetManager.cs`). Shrinking art inside the 256×256 canvas is normalised back to the same on-screen size.
- `hanami-pet.json` mapping (`PetMapping` in `PetAnimations.cs`) has no scale field — only `animations`, `swing`, `imagePixels`. Settings only has the global `PetSettings.Scale` (0.5–2).

## What the pack already declares

`omen-cat` v1.0.1 `hanami-pet.json` contains:

```json
{
  "scale": 0.4,
  "swing": [9, 7, 1, 8, 10]
}
```

(plus its existing custom anchors/animations). Unknown fields are currently ignored, so this is backward compatible. Frame content is also scaled to 40% in-canvas toward each frame's anchor, so anchors (floor 128,256; grip 128,16; ceiling 128,8; wall 24,256; windowsill seat) are unchanged.

## Ask

1. Add `Scale` (double?, default null) to `PetMapping` in `PetAnimations.cs`, deserialised from `hanami-pet.json` `"scale"`.
2. In `PetSize.ScaleFor`, multiply the normalised scale by `mapping.Scale` when present. Clamp the declared value to a sane range (suggest 0.1–3) so a bad pack cannot render invisible or screen-filling; keep the existing overall clamp behaviour coherent.
3. Anchors/contact points must scale with the pet (they already derive from the same scale factor — verify grip point, floor baseline, wall/ceiling/windowsill anchors stay glued at 0.4).
4. Global `PetSettings.Scale` should compose multiplicatively on top, unchanged.
5. Packs without `"scale"` render exactly as today (no behaviour change).
6. Tests: unit test ScaleFor with scale 0.4 / absent / out-of-range; manual check with Omen Cat v1.0.1 ZIP next to a humanoid pack (cat ≈ 40% height), drag/swing grip point steady, wall climb + ceiling hang + windowsill sit still aligned.

## Also note (separate, owner-observed)

Re-importing an already-added pack ZIP creates a duplicate (new GUID in `PetPackReader.ImportZip → Adopt → PetLibrary.Add`, no dedupe). Owner asked whether re-adding replaces — it does not. If you touch import code, consider matching on pack name/source and offering replace; not required for the scale change.

## Out of scope

Catalogue/browse integration (see `docs/HANDOVER-HANAMI-BROWSE.md`), publishing, per-pet user size slider in Settings (possible follow-up; pack-declared scale is the ask).
