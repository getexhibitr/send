# Exhibitr Send: rules for AI coding tools

Tier 2 (public app, strangers install it). Autonomy level 0. Specs and decisions live in the owner's private notes; this repo holds code and shipped guides only.

## Working with the owner
- The owner is a seasoned technical PM, not a developer. Lead with the result or the decision needed, in plain English. Explain a technical term once, briefly.
- Give click-by-click steps only if asked. Do the step yourself where you are allowed (open PRs, run checks).

## Hard rules
- Never push to main. Work on a branch (`es/<name>`) and open a pull request.
- Public repo: no secrets, keys, .env files, real customer, address or order data, and nothing private (internal names, paths, ids). Test fixtures use made-up data only. Check .gitignore before every commit.
- Never disable, skip or weaken a test, lint rule or check without written approval in the PR.
- Two failed attempts at the same fix: stop and write up the problem.
- No new dependency without saying why and getting approval.
- Never review or approve your own work. Do not merge or deploy beyond the autonomy level.
- One writer per branch. Reviewers comment; they do not push to the builder's branch.

## Needs the owner's explicit yes
Label buying, key handling, live-animal rules, the updater. Also anything touching money, live data, keys, sign-in or database structure.

## Test, deploy, roll back
- Test: `python -m pytest -q` (see README for setup).
- Deploy: releases are cut by the owner. AI tools cannot push tags.
- Roll back: mark the bad release a pre-release and publish a fix.

## Definition of done
Checks pass (Tests and Secret scan), the PR uses the template with a plain-English summary (what, why, tested, deferred), and each acceptance criterion in the PR is marked met or not met.

## If you are Codex
- Your role is independent reviewer. Comment only. Never push, merge, deploy or edit the builder's branch.
- Review the exact commit named. Check it against the PR's stated acceptance criteria and the rules above.
- Report each finding with file, line, severity, affected requirement and any missing test. Say "unclear" rather than guess.
- This repo is public: do not post security-sensitive findings on the PR. Send them to the owner privately.
- Do not read or write anything outside this repo and the vault zones the owner has approved.
