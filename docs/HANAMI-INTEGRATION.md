# Hanami integration

Hanami already has the right seams for this site:

- `BrowseWindow` / `BrowseSource` show locked-down third-party pet sites in tabs. Petdex and shimeji.org are the current sources.
- `PetPackReader.ImportZip` imports classic Shimeji-ee ZIPs and reads `hanami-pet.json` or `conf/actions.xml` mappings.
- Downloaded packs can carry a `source` (`site`, `slug`, `submittedBy`) so Hanami can credit the artist and mark the pack as added.

## Proposed Hanami change

Add a third browse source, **Hanami Shimeji**, once the site URL is stable:

- Start URL: the catalogue home page.
- Item page: `/pets/<slug>/` (today: `pack.html?slug=<slug>`; old `/#pack=<slug>` links redirect there).
- `ItemFromUrl` returns `<slug>` on a pack page and `null` elsewhere.
- `GetAsync` fetches the catalogue index, finds the pack, downloads its ZIP over HTTPS with a size cap, verifies the SHA-256 from the catalogue, then imports it through the existing ZIP importer.
- On import, set `source: { site: "hanami-shimeji", slug, submittedBy: <author> }`.
- Add a credit label for `hanami-shimeji` in Hanami's pet library UI, e.g. `by <author> · Hanami Shimeji`.
- Update Hanami's `docs/CONTRACTS.md` for the new `openBrowser` site value before changing code, per Hanami's own rules.

## Catalogue contract

The site publishes `data/catalog.json` conforming to `schemas/catalog.schema.json`. Hanami should treat it as untrusted input:

- HTTPS only, with an allowlisted host for the catalogue and downloads.
- Cap catalogue and ZIP sizes before and while streaming.
- Verify the ZIP checksum before import.
- Never use ZIP entry paths to write files; Hanami's importer already reads frames by name into paths it builds itself.
- Keep the browse window locked down: no settings bridge, no library access, separate browser profile, permissions denied.

## Download URL stability

Pack slugs and download URLs are part of the contract. Do not rename a published slug. If a pack is removed for rights or safety reasons, keep a tombstone response where practical so Hanami can show a clean “no longer available” state instead of a broken download.
