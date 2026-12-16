# Agent handoff: name-purge-record

- Status: complete
- Provider/agent: claude
- Objective: record the 2026-10-31 name purge of this public repo's history: manifest, ledger row, KF-11 review in the handoff
- Worktree and branch: `../portfolio-site-wt-2026-10-31-name-purge-record`, `agent/claude/2026-10-31-name-purge-record`
- Base and head commits: base `ed3d5e6`; head recorded at merge.
- Owned paths: `.intent/retirements`, `.agents/handoffs`
- Changed paths: `.intent/retirements/RET-2026-10-31-name-purge.md` (new, 74 lines), `.intent/retirements/LEDGER.md` (one row added), both in commit `9f9027a`. (This field and the blank ones below were filled on 2026-12-16 from that commit and from the manifest; the session left them blank.)
- Canonical inputs: not recorded by the session. The review section below and the manifest name the instruction of 2026-10-31 that the record rests on.
- Generated outputs: none
- External reads: not recorded by the session.
- External writes: none (the force-push and the PR merges were done before this session, by purge-one.sh and merge-prs.sh; see the manifest)
- Checks and results: not recorded by the session beyond what the manifest states: the bundle of the earlier history passed `git bundle verify` on 2026-10-31, and its sha256 is in the manifest and in the review section below.
- Decisions made: Read from the commit and the manifest, not from the session's own words. (1) The rewrite of this public repo's history is recorded as a retirement: one manifest and one ledger row, with the bundle that still holds the earlier history, so nothing is lost. (2) The count rule for large content changes was answered with a review section in this handoff instead of splitting the work to stay under the count.
- Unresolved risks or decisions: none recorded.
- Signal: none, this is a record filled after the fact; the decision it describes is already held in full by the manifest `.intent/retirements/RET-2026-10-31-name-purge.md` and its ledger row.
- Safest next action: none. To recover the earlier history, use the command in the manifest.

<!-- kf11:start -->
## KF-11 review: a content change over the threshold

This landing is one of 16 (the public theparlor site repos), 2 kit files each, 32 kit files in all plus
one manifest and one ledger row per repo. Rule KF-11 (any content change over 25 files, counted per
session and per day, lands only as a reviewed diff with the reviewer's yes in the description): the work
is not split to stay under the count.

**The reviewer's yes.** Brien, 2026-10-31, in reply to a message naming exactly these two kit comments in
all 16 public site repos: "address without permanently losing data".

| File | Change |
|---|---|
| `.agents/bin/agent_repo_audit.py` | kit file; 17 history line(s) across the seven kit substrings reworded by the rewrite (tip already public from PR) |
| `.agents/bin/retirement.py` | kit file; 17 history line(s) across the seven kit substrings reworded by the rewrite (tip already public from PR) |
| `.intent/retirements/RET-2026-10-31-name-purge.md` | added: the manifest (bundle, sha256, old and new main, recover command) |
| `.intent/retirements/LEDGER.md` | one row appended (file created with the kit's header where it was absent) |

Old main 855206649f3f, new main 59c09aafefa3. Bundle `portfolio-site-pre-name-purge-2026-10-31.bundle`, sha256 `0acc2787ecd86377793ae6d3477a7dfa366fb9dbe925fb46ec43172db636482a`.
Full record: `.intent/retirements/RET-2026-10-31-name-purge.md`.
<!-- kf11:end -->
