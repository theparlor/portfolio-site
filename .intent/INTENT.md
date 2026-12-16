---
title: portfolio-site, intent
type: intent
product: portfolio-site
maturity: draft
created: 2026-12-16
owner: brien
# Class and compliance profile (harness discipline spec, section 2.5). The repo is one static page.
# If it ever gains a build step, a script that runs on a schedule, a server or a model call, change
# the class to composite and hold the repo to the code bar: a test suite gates the land and every
# entry point reports to Witness.
product_class: document-shaped
baseline_compliance:
  tdd: partial  # a page lint and its tests gate every land (tools/page_lint.py, tools/test_page_lint.py)
  observability: waivered  # nothing here runs outside a land, so nothing can emit
  distributed_tracing: waivered  # no process in this repo makes or receives a call
  operational_dashboards: waivered  # no job, server or nightly run
  rationale: "One static page and no running code, so a lint at land stands in for a test suite and there is nothing to observe, trace or chart."
witness_actions: none (static site, one page; no job, hook, server or model call of its own; the one script is a lint that runs only inside a land, and the session kit reports each land)
---
# portfolio-site, intent

## Purpose

Give the portfolio one front door: a single page from which a visitor can reach each product's own page, and
then go behind the veil to the two systems that guided how the products were built, Intent (the operating
model) and Parallax (the overhead view). The publishing pattern this page belongs to is decision WS-DDR-107.

This section is read from the README and from the page as they stood on 2026-12-16. It records what they
already say and adds no new aim.

## What must stay true

- The page stays out of search engines until the launch decision is made. It is unlisted, not private: the page
  and this repo are public, and a robots tag and a robots file only ask search engines to stay away.
- Each product decides what it is, in its own repo. This page follows the products and never leads them.
- A figure on the page stands beside the date it was measured.
- The repo is public, so nothing private is written in it.

The rules an edit must keep, and the check that holds them, are in `CONTEXT.md` at the repo root.
