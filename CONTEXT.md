---
title: portfolio-site, context
type: index
maturity: draft
created: 2026-12-16
purpose: One line per file and folder of the portfolio-site repo, and the rules an edit here must keep
product: portfolio-site
---
# portfolio-site, context

The front door to the portfolio: one page that lists the products by measured use, links each one that has a page
of its own, and then leads behind the veil to the two systems that guided how they were built, Intent and
Parallax. The whole site is one file, `index.html`. It is the only thing this repo delivers. Nothing here runs in
service: no build step, no script on a schedule, no model call.

The page is unlisted on purpose: anyone with the address can read it, the repo is public, and the page asks search
engines to stay away. The publishing pattern it belongs to is decision WS-DDR-107.

What kind of repo this is (its class, and which parts of the fleet bar are partial or waivered and why) is declared
in the frontmatter of `.intent/INTENT.md`.

## What an edit here must keep

1. The page stays out of search engines until the launch decision is made. `index.html` carries
   `<meta name="robots" content="noindex, nofollow">` in its head and `robots.txt` says `Disallow: /`. Both stay.
2. The page describes, it does not decide. What a product is and does is settled in that product's own repo, and
   a card here follows it. A card's use label (daily, occasional or parked) is the measured one, as the page says.
3. A figure on the page stands beside the date it was measured. Nothing in this repo refreshes the figures, so an
   edit that changes one changes its date too.
4. No em dash, en dash, arrow glyph or ellipsis character, on the page or in the prose files. That covers the
   entity, CSS-escape and script-escape spellings of them.
5. The repo is public. Nothing private goes in it: no client name, no personal path, no working note. The kit's
   secret check reads every push and the house's public repo guard reads the repo each day; neither replaces care.
6. The root holds the page and its few companions only. A new file goes in a folder that fits it, or gets a row in
   the table below in the same commit.

`tools/page_lint.py` checks rules 1 and 4 before every land. A land is refused when it finds something.

## What is here

| Path | What it holds |
|---|---|
| `index.html` | The whole site: one hand-written page with its styles in a `style` block and one `script` block that holds the list of products and writes a card for each. Its two typefaces load from Google Fonts. It carries a `noindex, nofollow` robots tag. No build step and no generator writes it. |
| `README.md` | Five lines for a visitor to the repo: what the page is and what it leads to. |
| `robots.txt` | Tells every crawler to stay out (`Disallow: /`) while the page is unlisted. |
| `.nojekyll` | An empty marker that tells GitHub Pages to serve the files as they are, with no Jekyll build. Do not delete it as clutter. |
| `.gitignore` | Keeps desktop session worktrees, per-machine session-end event shards and Python bytecode out of the repo. |
| `AGENTS.md` | Instructions for an agent working here. The block between the session-kit markers is written by the kit installer. |
| `CONTEXT.md` | This index. |
| `tools/` | The page lint and its tests, which every land runs first. Indexed in `tools/CONTEXT.md`. |
| `.intent/` | `INTENT.md` (what the page is for, and the class declaration) and `retirements/` (the ledger of everything deliberately discarded from this repo, each row with the tag or bundle that still holds it). Indexed in `.intent/CONTEXT.md`. |
| `.agents/` | The session kit (parallel sessions, one worktree each): its scripts, hooks, policy, task records and handoffs. Written by the kit installer as its public render. Do not edit it by hand, apart from the handoff and task record of your own session and two keys in `repository-policy.json` that are this repo's own: the `pre_land` list and `handoff`. |

## Working here

- Never edit the primary checkout. Start a session (`python3 .agents/bin/session start <task> --own <path>`), work in
  the worktree it prints, then `session land` and `session finish`. The standard is `.agents/SESSIONS.md`.
- Before you land, run the two commands a land runs: `python3 -B tools/page_lint.py`, then
  `python3 -B -m unittest discover -s tools -p "test_*.py"`. A finding refuses the land.
- Fill your handoff before you land. This repo sets `"handoff": {"enforce": true}`, so a land whose handoff leaves
  Objective, Changed paths, Checks and results, Decisions made, Unresolved risks or decisions, or Safest next action
  blank is refused. Write `none` where there is nothing to say. A handoff that records a decision also needs a
  signal, or a line `- Signal: none, <why>`.

## What a land checks

`session land` runs the two `pre_land` entries in `.agents/repository-policy.json` on the tree that would land, and
stops with exit 1 if either fails. Both use only the Python standard library, with no network and no model call.

| Check | What it refuses |
|---|---|
| `tools/page_lint.py` | A page that lost its `noindex, nofollow` robots tag, a `robots.txt` that no longer keeps every crawler out, or a banned glyph in the page or the prose files, in any of its four spellings. |
| `tools/test_page_lint.py` | A lint that has stopped finding those defects. Each test breaks one thing in a throwaway copy and checks the lint names it. |

## Why full tests, evals and telemetry do not apply

The class in `.intent/INTENT.md` is `document-shaped`, as the house's harness discipline spec defines it (section 2.5).
One reason per dimension:

| Dimension | State | Reason |
|---|---|---|
| Tests (`tdd`) | partial | There is no product code to unit test. The page lint and its tests stand in, beside the kit's portability check, its secret check and the public repo guard's leak check. |
| Observability | waivered | A static page has no running process, so there is no action of its own to report to Witness. The lint runs only inside `session land`, and the land is what gets reported. |
| Distributed tracing | waivered | Nothing here calls another system, so there is no trace to carry. |
| Operational dashboards | waivered | There is no runtime state to show. The page is either served or not. |

If a build step, a scheduled job or a script that does more than check the page is ever added, the declaration is
wrong from that commit on: change the class, and the tests, Witness events and outcome line that code-shaped repos
owe apply from then.
