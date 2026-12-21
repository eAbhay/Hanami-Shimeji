# Submissions, licensing and takedowns

Uploads are not open yet. This document is the policy shape to implement before they open.

## Principles

- **Moderated, not instant.** A submission becomes public only after validation and human review.
- **Rights metadata is mandatory.** Author/creator, character/source, licence or permission basis, and attribution text are required fields.
- **Fan art needs care.** Naming the original anime/game and crediting the pack artist does not by itself grant redistribution rights. Packs based on third-party characters should be published only under a clear permission/licence basis or a deliberate owner-approved fan-work policy with takedown handling.
- **No direct-to-git uploads.** Submitted ZIPs go to quarantine storage. Approved downloads move to release/object storage. Git history should not become the archive of removed content.

## Submission checklist

A submission must include:

- Pack name, slug proposal, description and tags.
- Author/creator name and contact or profile link.
- Character/source and original rights holder where known.
- Licence or permission basis for redistribution, plus exact attribution text.
- ZIP in the format described in `docs/PACK-FORMAT.md`.
- Preview image/animation and a contact sheet.
- Confirmation that the submitter made the pack or has permission to submit it.

## Automated validation

Before human review:

- ZIP safety: entry count/size caps, no absolute paths, no `..` traversal, no executable payloads.
- Pack validation with `tools/validate_pack.py`.
- Image checks: PNG decoding, shared canvas size, transparency, frame count, file sizes.
- Metadata schema validation.
- Duplicate slug/checksum detection.

## Human review

Review for:

- Character identity and pose quality at desktop-pet size.
- Anchor/contact-point correctness.
- Offensive, unsafe or deceptive content.
- Rights/attribution completeness.
- Whether the pack actually imports into Hanami and behaves on floor, wall, ceiling, drag and sleep.

## Takedowns

Provide a visible contact for rights holders. On a credible takedown request, disable the download first, then review. Keep the pack slug reserved after removal so old Hanami source references do not silently point at a different pack.
