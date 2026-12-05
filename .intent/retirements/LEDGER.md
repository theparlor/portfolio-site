---
title: Retirement ledger
type: reference
maturity: living
created: 2026-10-31
---
# Retirement ledger

Every branch, stash, or worktree deliberately discarded from this repo, with a pointer to the tag that still holds it
and a manifest of what it contained. Nothing listed here is gone: recover any row with the command in its manifest.
Grep this directory before concluding that anything was lost.

| Retired | Name | Kind | Holds it | Tip | Last real commit | Unique commits | Files | Why | Manifest |
|---|---|---|---|---|---|---|---|---|---|
| 2026-10-31 | portfolio-site-wt-2026-10-31-public-render | worktree | tag `archive/agent/claude/2026-10-31-public-render-2026-10-31` | 59c09aaf | 2026-10-26 | 0 | 0 | Retired, work not on main: leftover of the 2026-10-31 public-render session: its one commit landed as the merged public-render PR, then the name purge rewrote history; nothing beyond main. | [RET-2026-10-31-session-retire-0452.md](RET-2026-10-31-session-retire-0452.md) |
| 2026-10-31 | pre-purge history (two client names in vendored kit comments) | history-rewrite | bundle `portfolio-site-pre-name-purge-2026-10-31.bundle` in ~/.local/state/retired-history-bundles/ (sha256 0acc2787ecd8, verified) + local tag `archive/pre-name-purge-2026-10-31` (never pushed) | 8552066 | 2026-10-31 | 60 commits rewritten to 58 | 17 kit lines | Two kit provenance comments named a client in this public repo (guard Check 33, 2026-10-31); purged at egress on Brien's 2026-10-31 instruction "address without permanently losing data", bundle first; new main 59c09aa | [RET-2026-10-31-name-purge.md](RET-2026-10-31-name-purge.md) |
| 2026-12-05 | portfolio-site-wt-2026-11-23-site-wording-2026-11-23 | worktree | tag `archive/agent/claude/2026-11-23-site-wording-2026-11-23-2026-12-05` | 17ad4a0b | 2026-11-23 | 0 | 0 | Worktree reaper: kit worktree, work on main (tip is on origin/main), idle 271 h. | [RET-2026-12-05-worktree-reaper-0140.md](RET-2026-12-05-worktree-reaper-0140.md) |
