# Hanami Shimeji — agent guide

This repository is the public catalogue/glossary and pack-format home for Shimeji desktop-pet packs made for **Hanami** (`eAbhay/Hanami`). It is deliberately separate from the Hanami Windows app.

Read this file first, then only the docs relevant to the task:

- `docs/ARCHITECTURE.md` — system shape and why creation is private/agentic.
- `docs/PACK-FORMAT.md` — the pack contract Hanami can import.
- `docs/HANAMI-INTEGRATION.md` — how Hanami should browse/download from this site.
- `docs/SUBMISSIONS.md` — uploads, moderation, attribution, licensing and takedowns.
- `schemas/pack.schema.json` — metadata for one published pack.
- `schemas/catalog.schema.json` — the generated catalogue index.

## Product rules

1. **Creation is private and agentic.** Do not add public AI generation to the website. Generating anime/game-character poses costs tokens, needs reference/consistency QA, and is for the owner through Muse/Claude Code unless the owner explicitly changes this.
2. **The website is a glossary/catalogue first.** It lists packs, shows animated previews and credits, and offers downloads. Uploads are moderated submissions, never direct-to-public publishing.
3. **Hanami compatibility is the contract.** A published pack must import into Hanami without manual repair. Prefer the classic Shimeji-ee layout: `img/<Name>/shime1.png` … `shime46.png`, plus `hanami-pet.json` when custom anchors/animations are needed.
4. **Do not bundle third-party character art without rights metadata.** Every pack needs author/creator, source/character, licence or permission basis, and attribution text. Fan art is not automatically licensed for redistribution.
5. **Keep binaries out of git history where practical.** Catalogue metadata, previews and docs live here. Large downloadable ZIPs should move to object storage/CDN or GitHub Releases before public launch; user uploads must not be committed directly.
6. **No build step for the catalogue site unless there is a clear need.** The current site is static HTML/CSS/JS and reads `data/catalog.json`. Keep it deployable to GitHub Pages, Cloudflare Pages, Netlify or Vercel without secrets.
7. **Secrets never enter this repo.** API keys for image generation, storage, auth or moderation belong in the host/CI secret store.

## Pack quality bar

A pack is publishable only when:

- `tools/validate_pack.py` passes for the ZIP/folder.
- All frames are transparent PNGs, one shared canvas size, facing left unless a mapping says otherwise.
- Required Hanami frames exist: stand/walk/fall/resist/swing (`shime1`–`shime10` in the default numbering).
- A full-quality pack provides all 46 classic frames, including sit, wall climb, ceiling hang/climb, sprawl/sleep, bounce, jump and edge-sit where the character design allows.
- Anchors/contact points are checked: feet share a baseline; ceiling hands grip the ceiling line; edge-sit seat and dangling legs align.
- A contact sheet and animated previews have been visually checked for identity drift, extra limbs, cropped accessories, halo/fringe and unreadable detail at desktop-pet size.
- Metadata validates against `schemas/pack.schema.json`, including author, licence/permission basis, character/source and version.

## Working conventions

- Keep changes small and reviewable. Catalogue data changes should include the pack metadata and preview assets they depend on.
- Do not rename published pack slugs or download URLs casually; Hanami may store the slug as the pack source.
- Version packs semantically (`1.0.0`, `1.0.1`, …) and record checksums for downloadable ZIPs.
- When Hanami's importer changes, update `docs/PACK-FORMAT.md`, the validator and this file in the same change.
- Run the checks before committing:

```bash
python3 tools/validate_catalog.py
python3 -m py_compile tools/validate_pack.py tools/validate_catalog.py tools/build_catalog.py
```

## Decisions (owner-approved 2026-12-21)

- **Visibility:** private now, public at launch. Name stays `Hanami-Shimeji`.
- **Hosting/domain:** GitHub Pages or Cloudflare Pages on a free subdomain first; custom domain only at public launch.
- **Download storage:** GitHub Releases for pack ZIPs in v1; move to object storage/CDN (e.g. Cloudflare R2) when uploads open. No pack ZIPs in git history.
- **Uploads:** invite-only, moderated submissions at launch — never direct-to-public. Open to everyone only once moderation is proven. Auth/moderation provider (Cloudflare Pages + R2 + D1/Workers, or Supabase) is chosen when the submission API is built, not before.
- **Licence:** MIT for the site/tooling code (see `LICENSE`). Pack licences remain per-pack, with mandatory author/source/rights metadata and a takedown path.
- **First packs:** two separate Shimeji packs of Omen from Valorant — `omen-chibi` (chibi Omen) and `omen-cat` (cat Omen: black cat, purple hood/cape, tail, wool ball in the default pose). These are the pipeline test packs; neither is published yet.
