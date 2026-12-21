# Architecture

## Decision: separate repo

Hanami Shimeji should be a separate repository from Hanami.

Hanami is a Windows desktop app with its own release cadence. The Shimeji catalogue is public web content: pack metadata, previews, downloads, submission policy and eventually moderated uploads. Coupling them would make the app repo carry web/catalogue churn and make the website wait on app releases. The stable boundary between them is the **pack format** plus a small catalogue/download contract.

## Shape

```text
Private creation (owner only)
  Muse Shimeji Pack Maker / Claude Code / image tools
        │  approved frames + metadata
        ▼
Validation + packaging
  tools/validate_pack.py, contact sheet, previews, checksum
        │
        ▼
Hanami-Shimeji repo
  pack metadata, previews, docs, static catalogue site
        │                         │
        ▼                         ▼
Public website              Hanami app
  browse/search/download    Browse tab + Get pet
```

Public uploads, when opened, enter as **moderated submissions**:

```text
Uploader → submission form/API → quarantine storage → validation
         → human review (quality + rights) → publish metadata/preview/download
```

Uploads must not publish directly, and uploaded ZIPs must not be committed straight into git history. Git history is a bad place for large binaries and for content that may need takedown.

## Why creation is not public

The existing Muse Shimeji Pack Maker is a private, zero-drawing creation interface: parametric original characters, or one uploaded image transformed as a whole. Recognisable anime/game characters need a different pipeline: locked master reference, character bible, per-pose generation/editing, cleanup, alignment and QA. That costs tokens/compute per pack and can drift in identity, outfit, proportions or accessories. Keeping it agentic/private avoids per-visitor cost, abuse and low-quality public generation.

## Hosting options

The catalogue site is static and can start on GitHub Pages, Cloudflare Pages, Netlify or Vercel.

Recommended growth path:

1. **V1:** static site + `data/catalog.json`; downloads from GitHub Releases or object storage.
2. **V2:** object storage/CDN for ZIPs and previews; catalogue generated from approved pack metadata.
3. **V3:** submission API with auth, quarantine bucket, validation worker and moderation queue. Cloudflare Pages + R2 + D1/Workers or Supabase are natural fits; choose based on cost and account preference.

## Caveats

- Anime/game characters are fan-art/IP territory. Attribution is necessary but not sufficient; every pack needs a licence/permission basis and a takedown path.
- A public upload feature creates moderation, spam, malware/ZIP-safety and storage-cost obligations.
- Consistent multi-pose character generation is the hard part, not the website.
- Hanami already imports classic Shimeji-ee sets, shimeji.org bundles and Petdex pets. New packs should target the classic layout first for maximum compatibility.
