#!/usr/bin/env python3
"""Tests for tools/page_lint.py, run as a pre-land gate beside the lint itself.

Why they exist: the lint is the only thing that refuses a land that would open this unlisted
page to search engines or bring a banned glyph back. A lint that has quietly stopped finding
anything looks exactly like a clean page, so each test builds a small tree with one real defect
and proves the lint still names it, and the last group proves the command exits 1, which is what
makes `session land` refuse.

Every glyph here is written as an escape, so this file carries none. The script escapes the
last-but-one group plants in a page are built from a backslash constant, so this file's own
source never holds one either.

Run: python3 -m unittest discover -s tools -p "test_*.py"
"""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import page_lint  # noqa: E402

EM, EN, BAR, RIGHT, ELLIPSIS = "\u2014", "\u2013", "\u2015", "\u2192", "\u2026"
FENCE = "```"
BS = chr(92)  # one backslash; a script escape in a fixture is BS + "u" + the code point

# The clean page has the shape of this repo's real page: a style block, body text, and a script
# block whose list holds the words of a card. Its card uses a script escape for a mark that is
# not banned (2692), so a lint that refused every script escape would fail the clean-tree test.
GOOD_PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="robots" content="noindex, nofollow">
<title>A page</title>
<style>
  .mark::before{content:"\\2692"}
</style>
</head>
<body><p>Plain words, a hyphen-ated one, and a mark: &#9874; &amp; done.</p>
<script>
  const CARDS = [{n:"A card",d:"Card text, and a mark: @BS@u2692 done."}];
</script>
</body>
</html>
""".replace("@BS@", BS)
CARD_LINE = 13  # the line of GOOD_PAGE that holds the card's words
GOOD_ROBOTS = "User-agent: *\nDisallow: /\n"


class TreeCase(unittest.TestCase):
    """Each test gets a throwaway folder holding a clean page, then breaks one thing in it."""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.write("index.html", GOOD_PAGE)
        self.write("robots.txt", GOOD_ROBOTS)
        self.write("README.md", "# A site\nPlain words: a colon, a comma, a hyphen - nothing else.\n")

    def tearDown(self):
        self._tmp.cleanup()

    def write(self, name, text):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def findings(self):
        return page_lint.lint(self.root)

    def assert_one_finding(self, *words):
        found = self.findings()
        self.assertEqual(len(found), 1, found)
        for word in words:
            self.assertIn(word, found[0])


class CleanTree(TreeCase):
    def test_clean_tree_has_no_finding(self):
        # Guards against a lint so strict it refuses every land: the clean fixture, which uses a
        # hyphen, an allowed entity and an allowed CSS escape, must pass untouched.
        self.assertEqual(self.findings(), [])

    def test_the_committed_page_is_clean(self):
        # Guards against this repo's own page, robots.txt or prose drifting while the gate is
        # skipped: the real tree beside this file must be clean, not only the fixtures.
        self.assertEqual(page_lint.lint(HERE.parent), [])


class Noindex(TreeCase):
    def test_tag_removed(self):
        # Guards against an edit that deletes the robots tag, after which the page is indexable.
        self.write("index.html", GOOD_PAGE.replace('<meta name="robots" content="noindex, nofollow">\n', ""))
        self.assert_one_finding("index.html", "no <meta name=\"robots\">")

    def test_tag_commented_out(self):
        # Guards against the tag being "kept" inside an HTML comment, where a text search still
        # finds it and a crawler does not.
        self.write("index.html", GOOD_PAGE.replace('<meta name="robots" content="noindex, nofollow">',
                                                   '<!-- <meta name="robots" content="noindex, nofollow"> -->'))
        self.assert_one_finding("index.html", "no <meta name=\"robots\">")

    def test_content_flipped_to_index(self):
        # Guards against the launch-day value landing early: the tag is present but says index.
        self.write("index.html", GOOD_PAGE.replace("noindex, nofollow", "index, follow"))
        self.assert_one_finding("index.html", "missing noindex and nofollow")

    def test_nofollow_dropped(self):
        # Guards against half the tag surviving an edit: noindex alone still lets links be followed.
        self.write("index.html", GOOD_PAGE.replace("noindex, nofollow", "noindex"))
        self.assert_one_finding("index.html", "missing nofollow")

    def test_tag_moved_out_of_head(self):
        # Guards against a layout edit that pastes the tag into the body, where it is not honoured.
        page = GOOD_PAGE.replace('<meta name="robots" content="noindex, nofollow">\n', "")
        page = page.replace("<body>", '<body><meta name="robots" content="noindex, nofollow">')
        self.write("index.html", page)
        self.assert_one_finding("index.html", "outside <head>")

    def test_attribute_case_and_spacing_still_pass(self):
        # Guards against a false alarm on a tag a formatter rewrote: same meaning, other spelling.
        self.write("index.html", GOOD_PAGE.replace('<meta name="robots" content="noindex, nofollow">',
                                                   '<META NAME="Robots" CONTENT="NOFOLLOW,noindex" />'))
        self.assertEqual(self.findings(), [])

    def test_page_missing(self):
        # Guards against the lint passing because the page it reads was renamed or deleted.
        (self.root / "index.html").unlink()
        self.assert_one_finding("index.html", "missing")


class RobotsTxt(TreeCase):
    def test_disallow_emptied(self):
        # Guards against `Disallow:` with nothing after it, which means "allow everything".
        self.write("robots.txt", "User-agent: *\nDisallow:\n")
        self.assert_one_finding("robots.txt", "no `Disallow: /`")

    def test_disallow_only_for_a_named_crawler(self):
        # Guards against the rule being narrowed to one crawler, leaving the rest with no rule.
        self.write("robots.txt", "User-agent: examplebot\nDisallow: /\n")
        self.assert_one_finding("robots.txt", "no group for `User-agent: *`")

    def test_star_group_only_partly_closed(self):
        # Guards against closing one folder and thinking the site is closed.
        self.write("robots.txt", "User-agent: *\nDisallow: /private/\n")
        self.assert_one_finding("robots.txt", "no `Disallow: /`")

    def test_allow_line_added(self):
        # Guards against an Allow line that reopens part of the site under the closed group.
        self.write("robots.txt", "User-agent: *\nDisallow: /\nAllow: /index.html\n")
        self.assert_one_finding("robots.txt", "Allow: /index.html")

    def test_comments_and_a_second_group_still_pass(self):
        # Guards against a false alarm on a valid file with a comment and a named group.
        self.write("robots.txt", "# keep out\nUser-agent: examplebot\nUser-agent: *\nDisallow: / # all of it\n")
        self.assertEqual(self.findings(), [])

    def test_file_missing(self):
        # Guards against robots.txt being deleted as clutter: no file means no rule.
        (self.root / "robots.txt").unlink()
        self.assert_one_finding("robots.txt", "missing")


class Glyphs(TreeCase):
    def test_em_dash_in_markdown_names_file_and_line(self):
        # Guards against the exact defect this lint was added for: an em dash in the README.
        self.write("README.md", f"# A site\nA surface {EM} for a product.\n")
        self.assert_one_finding("README.md:2", "em dash")

    def test_each_banned_glyph_in_the_page(self):
        # Guards against the table losing a row: every banned glyph must be caught in the page.
        for glyph, name in page_lint.BANNED.items():
            with self.subTest(name=name):
                self.write("index.html", GOOD_PAGE.replace("Plain words", f"Plain {glyph} words"))
                self.assert_one_finding("index.html:11", name)

    def test_entity_in_the_page(self):
        # Guards against the glyph coming back as an entity, which no search for the character finds.
        for entity, name in (("&mdash;", "em dash"), ("&#8212;", "em dash"), ("&#x2013;", "en dash"),
                             ("&rarr;", "right arrow"), ("&hellip;", "ellipsis")):
            with self.subTest(entity=entity):
                self.write("index.html", GOOD_PAGE.replace("Plain words", f"Plain {entity} words"))
                self.assert_one_finding("index.html:11", name, entity)

    def test_css_escape_in_the_style_block(self):
        # Guards against the glyph being drawn by CSS (`content:"\2014"`), which is neither the
        # character nor an entity and still shows on the page.
        self.write("index.html", GOOD_PAGE.replace('content:"\\2692"', 'content:"\\2014"'))
        self.assert_one_finding("index.html:8", "em dash", "CSS escape")

    def test_css_escape_of_a_longer_code_point_is_not_a_finding(self):
        # Guards against a false alarm: \20140 is another character, not an em dash.
        self.write("index.html", GOOD_PAGE.replace('content:"\\2692"', 'content:"\\20140"'))
        self.assertEqual(self.findings(), [])

    def test_entity_in_markdown_prose(self):
        # Guards against an entity in markdown prose, which a renderer turns into the glyph.
        self.write("README.md", "# A site\nA surface &mdash; for a product.\n")
        self.assert_one_finding("README.md:2", "em dash", "&mdash;")

    def test_entity_named_in_a_code_span_or_fence_passes(self):
        # Guards against refusing a document that only names an entity (as this repo's index does).
        self.write("README.md", f"# A site\nWrite `&mdash;` never.\n\n{FENCE}\na &rarr; b\n{FENCE}\n")
        self.assertEqual(self.findings(), [])

    def test_arrow_list_marker_in_a_fence_passes_and_mid_line_arrow_fails(self):
        # Guards both sides of the list-marker carve-out: the marker is allowed, an arrow in the
        # middle of the same line is not.
        self.write("README.md", f"# A site\n\n{FENCE}\n{RIGHT} first point\n{FENCE}\n")
        self.assertEqual(self.findings(), [])
        self.write("README.md", f"# A site\n\n{FENCE}\n{RIGHT} first {RIGHT} point\n{FENCE}\n")
        self.assert_one_finding("README.md:4", "right arrow")

    def test_dash_and_ellipsis_in_a_fence_still_fail(self):
        # Guards against the carve-out widening: a fence never excuses a dash or the ellipsis.
        self.write("README.md", f"# A site\n\n{FENCE}\n{EN} item{ELLIPSIS}\n{FENCE}\n")
        found = self.findings()
        self.assertEqual(len(found), 2, found)
        self.assertIn("en dash", found[0])
        self.assertIn("ellipsis", found[1])

    def test_arrow_opening_a_line_outside_a_fence_fails(self):
        # Guards against reading the carve-out as "any line-initial arrow": it needs the fence.
        self.write("README.md", f"# A site\n{RIGHT} first point\n")
        self.assert_one_finding("README.md:2", "right arrow")

    def test_kit_files_skipped_and_handoffs_read(self):
        # Guards two things: a glyph in a kit-installed file (which this repo cannot fix) must not
        # block every land, and a glyph in a handoff (which this repo writes) must still be caught.
        self.write(".agents/SESSIONS.md", f"kit text {EM} not ours\n")
        self.assertEqual(self.findings(), [])
        self.write(".agents/handoffs/2026-01-01-x.md", f"- Objective: a {BAR} b\n")
        self.assert_one_finding(".agents/handoffs/2026-01-01-x.md:1", "horizontal bar")

    def test_code_files_are_not_prose(self):
        # Guards against the lint refusing its own tests or a script for an escape table.
        self.write("tools/x.py", f"EM = '{EM}'\n")
        self.assertEqual(self.findings(), [])

    def test_no_prose_file_is_a_finding(self):
        # Guards against a silent pass when the file listing breaks and nothing is read.
        for name in ("index.html", "README.md", "robots.txt"):
            (self.root / name).unlink()
        self.assertTrue(any("no prose file" in f for f in self.findings()))


class ScriptEscapes(TreeCase):
    """This repo's page writes its product cards from a list in a script block, so the words a
    visitor reads are script strings. A glyph typed there as a script escape is not the
    character, not an entity and not a CSS escape, and it still shows on the page."""

    def card(self, text):
        self.write("index.html", GOOD_PAGE.replace("Card text", text))

    def test_four_digit_escape_in_a_card(self):
        # Guards against the defect this group was added for: a card description that draws an
        # em dash with a script escape, which the three other readings all miss.
        self.card(f"Card {BS}u2014 text")
        self.assert_one_finding(f"index.html:{CARD_LINE}", "em dash", "script escape", f"{BS}u2014")

    def test_every_banned_glyph_in_both_spellings(self):
        # Guards against the script reading covering fewer glyphs than the table: each of the
        # eight must be caught as four hex digits and inside braces, in either letter case.
        for glyph, name in page_lint.BANNED.items():
            code = f"{ord(glyph):04X}"
            for spelling in (f"{BS}u{code}", f"{BS}u{code.lower()}", f"{BS}u{{{code}}}"):
                with self.subTest(name=name, spelling=spelling):
                    self.card(f"Card {spelling} text")
                    self.assert_one_finding(f"index.html:{CARD_LINE}", name, "script escape")

    def test_braces_with_leading_zeros(self):
        # Guards against padding the code point to slip past the reading: the browser ignores
        # leading zeros inside the braces.
        self.card(f"Card {BS}u{{002026}} text")
        self.assert_one_finding(f"index.html:{CARD_LINE}", "ellipsis", "script escape")

    def test_doubled_backslash_is_not_an_escape(self):
        # Guards against a false alarm: two backslashes are one written backslash, so the page
        # shows the letters and digits, not the glyph.
        self.card(f"Card {BS}{BS}u2014 text")
        self.assertEqual(self.findings(), [])

    def test_tripled_backslash_is_an_escape(self):
        # Guards against reading "more than one backslash" as safe: three are one written
        # backslash followed by a real escape.
        self.card(f"Card {BS}{BS}{BS}u2014 text")
        self.assert_one_finding(f"index.html:{CARD_LINE}", "em dash", "script escape")

    def test_longer_code_point_in_braces_is_not_a_finding(self):
        # Guards against a false alarm: 20140 inside braces is another character.
        self.card(f"Card {BS}u{{20140}} text")
        self.assertEqual(self.findings(), [])

    def test_same_letters_outside_a_script_block_are_not_a_finding(self):
        # Guards against a false alarm on body text that names an escape: outside a script block
        # the browser shows the backslash and the letters as they are.
        self.write("index.html", GOOD_PAGE.replace("Plain words", f"Plain {BS}u2014 words"))
        self.assertEqual(self.findings(), [])

    def test_script_tag_with_attributes_is_read(self):
        # Guards against the reading being skipped when the tag gains an attribute, as it would
        # if the list moved into a module script.
        page = GOOD_PAGE.replace("<script>", '<script type="module">').replace("Card text", f"Card {BS}u2192 text")
        self.write("index.html", page)
        self.assert_one_finding(f"index.html:{CARD_LINE}", "right arrow", "script escape")

    def test_typed_glyph_and_entity_in_a_card_are_still_caught(self):
        # Guards against the script block being left out of the older readings: a typed glyph and
        # an entity inside a card (which the script writes with innerHTML) are both findings.
        self.card(f"Card {EM} text")
        self.assert_one_finding(f"index.html:{CARD_LINE}", "em dash")
        self.card("Card &mdash; text")
        self.assert_one_finding(f"index.html:{CARD_LINE}", "em dash", "&mdash;")


class CommandExit(TreeCase):
    """`session land` reads only the exit status, so the status is tested through the command."""

    def run_lint(self):
        return subprocess.run([sys.executable, str(HERE / "page_lint.py"), "--root", str(self.root)],
                              capture_output=True, text=True)

    def test_clean_tree_exits_zero(self):
        # Guards against a gate that refuses a clean land.
        done = self.run_lint()
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertIn("page lint ok", done.stdout)

    def test_a_finding_exits_one_and_is_printed(self):
        # Guards against the worst failure: the lint finds the defect, prints it, and still exits
        # 0, so the land goes through.
        self.write("index.html", GOOD_PAGE.replace("noindex, nofollow", "index, follow"))
        self.write("README.md", f"# A site\nA surface {EM} for a product.\n")
        done = self.run_lint()
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assertIn("missing noindex and nofollow", done.stdout)
        self.assertIn("README.md:2: em dash", done.stdout)
        self.assertIn("2 finding(s)", done.stdout)


if __name__ == "__main__":
    unittest.main()
