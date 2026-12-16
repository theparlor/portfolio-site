# Agent handoff: site-wording-2026-11-23

- Status: complete
- Provider/agent: claude
- Objective: Correct the portfolio page to the measured account: lead with the operating model, label each engine by its measured use, and show working names by purpose. (This field and the ones below were filled on 2026-12-16 from commit `17ad4a0`, whose subject is the source of this sentence; the session left them blank.)
- Worktree and branch: `../portfolio-site-wt-2026-11-23-site-wording-2026-11-23`, `agent/claude/2026-11-23-site-wording-2026-11-23`
- Base and head commits: base `417c1b9`; head recorded at merge.
- Owned paths: `index.html`
- Changed paths: `index.html` (79 lines added and 53 removed in commit `17ad4a0`)
- Canonical inputs: not recorded by the session. The page itself says where its figures come from: use tiers measured over 60 days as of 2026-11-15, the other figures measured on or before 2026-11-22, and the week of landings is the baseline week recorded on 2026-11-14.
- Generated outputs: none
- External reads: not recorded by the session.
- External writes: none
- Checks and results: not recorded by the session. Read back on 2026-12-16: `index.html` at `17ad4a0` carries no banned glyph, no entity or escape that renders as one, and keeps its `noindex, nofollow` robots tag (`tools/page_lint.py` passes on it).
- Decisions made: Read from the commit, not from the session's own words. (1) The page leads with the operating model and its measured figures (title, headline, opening paragraph and four figures with their measurement dates), where it had led with the products as tools to pick up. (2) Each engine's label is its measured use over 60 days (daily, occasional or parked), where it had been "in play" or "scaffolded"; two engines are shown as parked. (3) Engines whose repository name is a working name are shown by what they are for, with the working name under it; the list grew from 22 entries to 28, and an engine with no description page says so in place of a link. (4) The page describes itself as unlisted, not as private: the banner and the footer now say that the page and its repository are public and that search engines are only asked to stay away. (5) Every em dash and arrow on the page was replaced with a comma, a colon, a full stop or a word, in the card text, the entity spellings and the link labels.
- Unresolved risks or decisions: none recorded by the session. One thing to know, read on 2026-12-16: the figures on the page are dated and are not refreshed by anything in this repo, so a figure such as the session kit version shows the value measured in November until someone edits the page.
- Signal: none, this is a record filled after the fact from the commit; the wording it describes is already on the page, and the dated figures are returned to the fleet run that asked for this record, where refreshing the page can be weighed.
- Safest next action: none. A later edit to the page should keep "unlisted" as the word for its status and keep each figure beside its measurement date.
