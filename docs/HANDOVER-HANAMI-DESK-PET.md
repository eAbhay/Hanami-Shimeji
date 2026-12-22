# Handover: Hanami "Desk pet" mode (typing companion)

Idea source: Instagram reel by Emily Wang (@emilywang1130), 2026-12-21 —
https://www.instagram.com/reel/DhN6UbkhHkE/ — a desk cat overlay that types
along with you. The reel's app is "LittleOne" (paid, closed source). Free
open-source equivalents exist (ayangweb/BongoCat, KuroCat forks), but Abhay
wants this built into Hanami instead of running another app.

## What to build

A new pet mode in Hanami: instead of roaming the taskbar/window tops, the pet
sits at a little desk/keyboard in a screen corner (draggable, click-through
except on the pet itself) and mirrors the user's input:

- **Typing:** each key press taps the matching paw (left/right half of the
  keyboard) and optionally lights the corresponding key on the drawn keyboard.
- **Mouse:** one paw follows/clicks with the mouse; eyes/head track the cursor.
- **Gamepad (later):** paws react to buttons/sticks.
- **Idle life:** blink, ear flicks, tail swish, knead when petted (click/hover),
  doze off with Zzz after idle timeout, wake on input.
- **Customisation:** size, opacity, corner/position, keyboard/mouse colours,
  left- or right-hand mouse, sounds off by default (optional key sounds later).
- **Streamer extras (later):** green-screen background toggle, works over
  borderless-fullscreen games.

## Privacy rules (non-negotiable)

This feature needs global input observation, so it must be visibly safe:

- Opt-in setting, off by default, with plain-language explanation in settings UI.
- Never record, store, or transmit keystrokes. Reduce each key event in memory
  to the minimum needed for animation (e.g. left/right paw + keycap highlight
  index), then discard it. No key history, no counts tied to content.
- Pause/eyes-closed when a password field is focused (detect via UI Automation
  `IsPassword` where feasible; at minimum a manual privacy toggle that hides
  the keyboard and shows only paws).
- No network access for this feature. Document this in README/settings copy.

## Implementation sketch (Hanami, C#/.NET WPF)

- Follow Hanami's `CLAUDE.md`: `docs/CONTRACTS.md` first for any host/page
  message or settings-shape change; web code stays offline, no build step.
- Input: prefer Raw Input (`RegisterRawInputDevices` with `RIDEV_INPUTSINK`)
  for keyboard/mouse so it works over games; fall back to
  `WH_KEYBOARD_LL`/`WH_MOUSE_LL` hooks if Raw Input proves awkward in WPF.
  Keep the hook callback trivial (enqueue paw events; animate on the existing
  pet timer). Note anti-cheat/fullscreen-exclusive limits honestly in UI copy.
- Window: reuse the `PetWindow` pattern (topmost, layered, transparent);
  add click-through (`WS_EX_TRANSPARENT`) with hit-testing only on the pet
  body for drag/pet interactions.
- Art: Shimeji packs don't have typing poses, so v1 needs its own pose set.
  Options, in order of preference:
  1. A parametric/vector desk cat drawn in code (recolourable coats, seasonal
     accessories) — matches the reel and avoids per-pack art.
  2. A new pack pose family in `hanami-pet.json` (e.g. `deskIdle`, `typeLeft`,
     `typeRight`, `mousePaw`, `sleepDesk`) so catalogue packs can opt in;
     the pack pipeline can generate these frames later.
  Ship (1) first; design the mapping so (2) can reuse the same brain.
- Brain: a small state machine beside `PetBrain` (typing burst → excited,
  idle → doze, petting → knead/purr state), driven by the existing 25 Hz
  pet timer; keep CPU near zero when idle (throttle when nothing changes).
- Settings: mode per pet item (roam vs desk), position, size, opacity,
  keyboard colours, mouse hand, sounds on/off, privacy mode. Persist with
  the existing settings shape via CONTRACTS.md.

## Acceptance checks

- Typing in another app taps the correct paw with no perceptible lag;
  holding a key doesn't machine-gun the animation.
- Mouse movement/clicks move the mouse paw; eyes track cursor.
- Click-through everywhere except the pet; dragging repositions and persists.
- Idle doze and wake work; petting triggers knead state.
- With the feature off, no input hooks are installed (verify).
- Password-field focus pauses keycap highlighting (or privacy toggle does).
- CPU/memory stay negligible over an hour of mixed typing/idle.
- Tests + CONTRACTS.md + README/settings copy updated in the same change.
