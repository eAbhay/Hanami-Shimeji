# Hanami Shimeji 🌸

A catalogue/glossary of Shimeji desktop-pet packs for **Hanami**, Abhay's Windows live-wallpaper app with desktop pets.

This repo is separate from Hanami on purpose:

- **Hanami** is the Windows app: wallpaper, screensaver and the pet runtime.
- **Hanami Shimeji** is the pack catalogue: previews, credits, downloads, pack-format docs and submission rules.
- **Creation stays private/agentic** for the owner through Muse/Claude Code, because anime/game-character pose generation costs tokens and needs consistency QA. The public site does not generate packs for visitors.

## What is here

- `index.html`, `assets/` — static catalogue site; no build step.
- `data/catalog.json` — generated catalogue index consumed by the site and, later, Hanami.
- `packs/` — one metadata folder per published pack.
- `schemas/` — JSON Schemas for pack metadata and the catalogue.
- `tools/` — pack/catalogue validation and catalogue generation.
- `docs/` — architecture, pack format, Hanami integration and submission policy.
- `AGENTS.md` — instructions for Claude Code and other agents working in this repo.

## Run locally

```bash
python3 -m http.server 8765
```

Then open <http://localhost:8765/>.

## Validate

```bash
python3 tools/validate_catalog.py
python3 tools/validate_pack.py path/to/pack.zip
```

## Status

Packs: **Omen Cat**, **Omen Chibi** and **Jett Chibi** (all v1.0.0, beta releases; see `packs/`). Uploads are not open yet.

Decisions locked in on 2026-12-21: private repo until public launch; GitHub/Cloudflare Pages on a free subdomain first (custom domain at launch); pack ZIPs on GitHub Releases in v1, object storage/CDN later; invite-only moderated submissions at launch; MIT for the site/tooling code, per-pack licences for packs. See `AGENTS.md` and `docs/ARCHITECTURE.md`.

Omen has two separate Shimeji packs (cat and chibi); the queue of upcoming packs is in `docs/PACK-QUEUE.md`.
