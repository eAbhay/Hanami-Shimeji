# Shimeji pack queue

Owner-approved automation flow (2026-12-22): razor works this queue
one pack at a time, full pipeline with no stage gates — character
bible, master reference, all 46 frames, contact sheet, preview GIF,
validated ZIP with custom anchors. The owner only approves the FINAL
pack (or requests changes) before anything is pushed/published for
that pack: no catalogue entry, no release, no source commit before
that approval. Finals are NOT announced in chat (owner checks the
Shimeji Pack Queue UI himself from time to time); razor updates the
UI status + bundle silently. Razor starts the next queued pack
automatically after finishing one, without asking first; pause the
queue if five finals are awaiting approval (owner raised cap 2026-12-22), or when the owner says stop.

Publishing route (owner-chosen 2026-12-22): razor's GitHub connector
only pushes text, so finished bundles accumulate in one drop folder
(`~/workspace/your_files/shimeji-bundles/`, repo-mirroring paths,
also zipped as `shimeji-bundles.zip`, packs/ only — no docs/tools/
readme in downloads; razor commits text updates himself). Owner runs
`python3 tools/publish_bundles.py --zip <downloaded.zip> --write --release`
from the repo root; the script merges only packs/ entries from the zip
(any docs/tools/readme entries are ignored), then publishes
(reads every packs/*/pack.json, rebuilds+validates ZIPs, rebuilds
catalogue, creates missing beta releases, skips existing/stable),
then commits and pushes himself. `--release` makes one silent
pre-release per pack; GitHub Actions run once per push to `main`
(Validate + Deploy), never per release/tag. See README-BUNDLES.md.

Default style: chibi (like omen-chibi), 256x256, facing left,
side-profile windowsill sit, both-hands ceiling hang, fan-work
attribution per pack. Cat variants only where marked.
**Stand rule (2026-12-23): shime1 must be a side-profile stand facing
left, same scale/baseline as walk frames shime2/3 — Hanami alternates
stand/walk while walking, so a front-facing stand flickers. See
docs/PACK-FORMAT.md. QA every pack's shime1|2|3 strip before final.**
**Walk rule (2026-12-23): cycle plays 2·1·3·1, so shime2/shime3 are
opposite arm+leg phases; head+body side-profile facing left in all
of 1/2/3. QA the 2|1|3 strip in play order.**

## Done / awaiting final approval

- [x] omen-cat — beta release published
- [ ] omen-chibi — final presented 2026-12-21, awaiting publish/tweak

## Queue (confirmed 2026-12-22, owner additions appended; UI: Shimeji Pack Queue space)

1. [ ] jett-chibi — Valorant
2. [ ] sage-chibi — Valorant
3. [ ] killjoy-chibi — Valorant (turret/alarmbot extras)
4. [ ] reyna-chibi — Valorant
5. [ ] chamber-chibi — Valorant
6. [ ] gekko-chibi — Valorant (Wingman cameo extras)
7. [ ] neon-chibi — Valorant
8. [ ] yoru-chibi — Valorant
9. [ ] gojo-chibi — Jujutsu Kaisen
10. [ ] anya-chibi — Spy x Family
11. [ ] luffy-chibi — One Piece
12. [ ] pikachu — Pokemon (quadruped, cat-pipeline style)
13. [ ] frieren-chibi — Frieren: Beyond Journey's End
14. [ ] fern-chibi — Frieren: Beyond Journey's End
15. [ ] stark-chibi — Frieren: Beyond Journey's End
16. [ ] deku-final-chibi — My Hero Academia (final form)
17. [ ] bakugo-chibi — My Hero Academia
18. [ ] todoroki-chibi — My Hero Academia
19. [ ] ochaco-chibi — My Hero Academia
20. [ ] all-might-chibi — My Hero Academia

- Leap-off QA: shime17 faces right, away from wall (opposite shime13/14); check 13|17 strip.
- Walk QA: 1·2·1·3 loop; shime2/3 unmistakably opposite phases, contralateral arm/leg (forward arm opposite forward leg), head/body left-profile. Near-duplicate 2/3 or same-side pacing = regenerate pair. Check combined strip.
