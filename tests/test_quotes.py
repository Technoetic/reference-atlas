"""Taking a quotation from a document, finding it again, and noticing one that was cut badly."""
from pathlib import Path
import random
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from quotes import cut_inside, matches, quote, unmarked_cut, visible
from spans import cite, locate

FILLER = 'Many words about something else that nobody asked for stand here.'
PAGE = '[Who said that? Identity and intent](https://arxiv.org/abs/2612.13980)'


class Quote(unittest.TestCase):
    def test_a_short_line_is_quoted_whole(self):
        self.assertEqual(quote(f'-  See {PAGE}   for details.'), f'- See {PAGE} for details.')

    def test_a_long_line_keeps_the_sentences_around_the_citation_and_marks_the_cuts(self):
        line = f'{FILLER} {FILLER} {FILLER} We follow {PAGE} here. It gives the rule. {FILLER} {FILLER} {FILLER}'
        text = quote(line, ['2612.13980'])
        self.assertIn(f'We follow {PAGE} here. It gives the rule.', text)
        self.assertTrue(text.startswith('… ') and text.endswith(' …'), text)
        self.assertTrue(matches(text, line) and not unmarked_cut(text, line))

    def test_a_table_row_keeps_the_cell_with_the_source_and_the_one_that_explains_it(self):
        line = f'| 12 | {PAGE} | {FILLER * 6} | short |'
        text = quote(line, ['2612.13980'])
        self.assertIn(PAGE, text)
        self.assertIn('Many words about something', text)
        self.assertNotIn('short', text)

    def test_a_link_and_a_code_span_are_never_cut(self):
        words = ['plain', 'words', 'end.', 'Next?', PAGE, '[A. B. `c d` e](https://example.org/a_(b))', '`x | y. z`', f'{PAGE}·[Two words](https://example.org/2)·`one. two`']
        for seed in range(300):
            pick = random.Random(seed)
            line = ' '.join(pick.choice(words) for _ in range(pick.randint(5, 90)))
            line = f'| {line} | {line[::-1]} |' if seed % 5 == 0 else line
            text = quote(line, [pick.choice(['2612.13980', 'example.org/2', 'nowhere'])])
            with self.subTest(seed=seed):
                self.assertTrue(matches(text, line), text)
                self.assertFalse(cut_inside(text, line), text)
                self.assertFalse(unmarked_cut(text, line), text)

    def test_a_bad_cut_is_noticed(self):
        line = f'First we read {PAGE}, then `run --all now` twice.'
        for text in ('First we read [Who said that? …', f'… and intent](https://arxiv.org/abs/2612.13980), then `run --all now` twice.', f'First we read {PAGE}, then `run …', '… --all now` twice.'):
            with self.subTest(text):
                self.assertTrue(matches(text, line) and cut_inside(text, line))
        for text in (line, f'… {PAGE}, then …', 'First we read …', '… `run --all now` …'):
            with self.subTest(text):
                self.assertFalse(cut_inside(text, line))
        self.assertTrue(unmarked_cut('First we read', line))
        self.assertFalse(unmarked_cut('First we read …', line))

    def test_a_link_counts_only_with_the_words_a_reader_sees(self):
        self.assertEqual(visible('[ab](https://example.org/very/long/address) c'), 4)


class Cite(unittest.TestCase):
    DOCUMENT = ['# Sources', '', 'The method is known. We took', f'it from {PAGE}', 'and changed the limit.', 'Another sentence stands here.', '', '- item one', '- item two']

    def test_a_sentence_that_runs_over_lines_is_quoted_whole(self):
        first, last, text = cite(self.DOCUMENT, 4, 'README.md', ['2612.13980'])
        self.assertEqual((first, last), (3, 6))
        self.assertEqual(text, f'The method is known. We took it from {PAGE} and changed the limit. Another sentence stands here.')

    def test_neither_a_heading_nor_a_list_item_runs_on(self):
        self.assertEqual(cite(self.DOCUMENT, 8, 'README.md'), (8, 8, '- item one'))
        self.assertEqual(cite(self.DOCUMENT, 1, 'README.md'), (1, 1, '# Sources'))

    def test_comment_signs_of_a_continued_line_are_left_out(self):
        code = ['# This follows the rule of', '# the first paper.', 'x = 1']
        self.assertEqual(cite(code, 1, 'tool.py'), (1, 2, '# This follows the rule of the first paper.'))

    def test_a_quotation_is_found_again_where_it_moved_to_and_nowhere_else(self):
        first, last, text = cite(self.DOCUMENT, 4, 'README.md', ['2612.13980'])
        moved = ['one', 'two', *self.DOCUMENT]
        self.assertEqual(locate(moved, text, 'README.md', near=first), (first + 2, last + 2))
        twice = [*self.DOCUMENT, *self.DOCUMENT]
        self.assertEqual(locate(twice, text, 'README.md', near=first + len(self.DOCUMENT)), (first + len(self.DOCUMENT), last + len(self.DOCUMENT)))
        self.assertIsNone(locate([line.replace('changed', 'kept') for line in self.DOCUMENT], text, 'README.md'))


if __name__ == '__main__':
    unittest.main()
