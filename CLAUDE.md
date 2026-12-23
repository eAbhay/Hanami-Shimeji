# Claude Code

Read `AGENTS.md` first. It is the source of truth for this repository's product rules, pack quality bar and open decisions.

## Pushing and deploying: always ask first

Never push or deploy on your own. This applies to every change, however small, and a go-ahead given for one change never carries over to the next.

- Pushes to `main` deploy the live website automatically (GitHub Pages, `.github/workflows/pages.yml`), so a push to `main` is a deploy.
- Making changes and committing locally is fine when asked. **Do not `git push`** (or run any workflow, create or edit a release, or change Pages or repository settings) until the owner has answered for that specific change.
- When a change is ready, ask the owner which they want:
  1. **Test first.** Run it locally for them to look at (or push to a branch / pull request), and do not touch `main`.
  2. **Push and deploy directly.** Push to `main` now.
- Wait for the answer. Do not pick for them, and do not treat "looks good", "go ahead" or an earlier "push and deploy" as approval for a different change.
