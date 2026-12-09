# AGENTS.md: rules for AI agents working in this repo

Applies to every AI agent here (Claude, Codex, others). Exhibitr Send is a public desktop app that helps breeders buy USPS shipping labels with their own EasyPost account. Money and keys are involved, so read this before changing anything.

## Hard stops: a human (Beacon) must say yes first
Do not make these changes on your own. Describe the change and stop.
- **Money:** anything that buys, refunds or prices a label, or touches the EasyPost wallet or payment flow.
- **Live data:** anything that sends a real request with a real (non-test) key, or reads or stores a user's real shipment or address data.
- **Keys:** how the EasyPost key is stored, read, logged or transmitted (`exhibitr_send/keystore.py`).
- **Auth and local security:** the launch token and 127.0.0.1-only binding (`exhibitr_send/security.py`).
- **Schema:** the saved settings or data format, because existing users' files must keep working.
- **Member email:** any email, message or notification sent to a person.
- **Updater and releases:** the update check, version bumps, tags and release builds.
- **CI and guardrails:** `.github/workflows/`, this file, CODEOWNERS, branch settings.

## How work flows
- One writer per branch. Only one agent or person commits to a branch at a time. Start a new branch for new work, named `es/<short-topic>` or `claude/<topic>`.
- Never push to `main`. Open a pull request. Beacon merges after approval.
- Open pull requests as drafts until the checks pass locally.
- Fill in the pull request template, including the acceptance check: how Beacon can see the change working in plain steps.
- Keep each pull request to one change. Small is better.

## Review agents (Codex and similar)
- Advisory only: read the pull request and comment. Never push commits, merge, approve in place of Beacon, or change settings.
- A review comment is a suggestion. The builder recommends, Beacon decides.

## When a check fails
- You get two tries to fix it. If it still fails, stop and tell Beacon what failed and what you tried.
- Never disable, skip, delete or loosen a test, check or workflow to get green. Never use `--no-verify`, and never push an empty commit to re-run CI.

## Secrets and security
- Never commit secrets, keys, `.env` files, real shipment data or label files. Tests use fake or test-mode values only.
- This repo is public. If you find a security problem, do not write it in a pull request, issue or comment. Tell Beacon privately in your reply to them, and let them decide how to disclose it.
- The app listens on 127.0.0.1 only and checks a token on every request. Do not weaken either.

## Commands
```
pip install -r requirements-dev.txt
python -m compileall -q exhibitr_send tools tests
python -m pytest -q
```
Required checks on every pull request: **Tests** and **Secret scan**.

## Style
- Python, Flask, no new dependencies without asking (pin versions in requirements files).
- Explain changes in plain English. Beacon is not a developer.
