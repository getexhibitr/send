# AGENTS.md: Exhibitr Send

Rules for any AI coding tool working in this repo. Tier 2 (public, strangers install it). Autonomy level 0 until the owner records a promotion.

## What this is
A free desktop app (Python/Flask, local only) that lets breeders quote and buy USPS labels with their own EasyPost key, with live-animal rules built in. Specs, decisions and the backlog (ES-01 to ES-12) live in the owner's vault, which is the master. This repo holds code and shipped guides only.

## Hard rules
- Work on a branch (`es/<name>`), open a pull request, never push to `main`. Merge only when the owner says so.
- Never commit secrets, keys, real addresses, labels or order data. Run the tests and secret scan before every PR.
- Never disable, skip or weaken a test, check or workflow to get green.
- Do not edit `.github/` (workflows, CODEOWNERS) without the owner's approval in the PR.
- No new packages without approval. Pin versions.
- Two failed attempts at the same fix: stop and write up what you tried.
- The app listens on 127.0.0.1 only, behind the per-launch token in `exhibitr_send/security.py`. Do not loosen it.

## Stop and ask first (approval flags)
Label buying, key handling (keychain), live-animal rules, the updater, anything that sends data off the user's machine, sign-in, money. Backlog items marked `risk: approval` (for example ES-07) always need a human yes before merge.

## How to test
`pip install -r requirements-dev.txt`, then `python -m pytest -q`. Tests must not call the real EasyPost; use fakes. Real-key checks are done by the owner with a Test key.

## Definition of done
Matches the backlog item's acceptance notes, tests cover it, CI green, PR template filled in, plain-English summary of what changed and what to try.

## Releases
Claude sessions cannot push tags. The owner publishes releases. Roll back by marking the release a pre-release and publishing a fix.

## Working with the owner
Short plain-English summaries; lead with the result. No jargon or click-by-click steps unless asked, except where the owner must act on an unfamiliar topic.
