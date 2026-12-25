"""Which addresses in the documents of a cited repository count as sources, and where each one stands."""
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from addresses import mentions

PAGE = 'https://nodejs.org/api/sqlite.html'
STRUCTURE = 'https://en.wikipedia.org/wiki/B-tree_(structure)'


def found(line, file='README.md'):
    """[(key, address as written), ...] for one line of a document."""
    return [(key, raw) for key, places in mentions({file: [line]}).items() for _, _, raw in places]


class Mentions(unittest.TestCase):
    def test_marks_and_particles_around_an_address_are_not_part_of_it(self):
        for line in (PAGE, f'<{PAGE}>', f'({PAGE}).', f'`{PAGE}`,', f'**{PAGE}**', f'| {PAGE} |', f'[SQLite]({PAGE})를 봅니다.', f'근거는 {PAGE}에 있습니다', f'"{PAGE}";'):
            with self.subTest(line):
                self.assertEqual(found(line), [(f'url:{PAGE}', PAGE)])
        for line in (STRUCTURE, f'({STRUCTURE})', f'{STRUCTURE}를 봅니다'):
            with self.subTest(line):
                self.assertEqual(found(line), [(f'url:{STRUCTURE}', STRUCTURE)])

    def test_numbers_count_without_an_address(self):
        for line, key, raw in (('see arXiv:2502.12110v3.', 'arxiv:2502.12110', 'arXiv:2502.12110v3'), ('doi:10.1145/3654991를 봅니다', 'doi:10.1145/3654991', '10.1145/3654991'),
                               ('RFC 9846, section 4', 'doi:10.17487/rfc9846', 'RFC 9846'), ('(CVE-2025-1094)', 'cve:CVE-2025-1094', 'CVE-2025-1094')):
            with self.subTest(line):
                self.assertEqual(found(line), [(key, raw)])
        self.assertEqual(found('version 10.1/2, build 1.10.1145/3 and RFCs'), [])

    def test_a_number_may_touch_korean_words_but_not_latin_ones(self):
        self.assertEqual(found('RFC 9846과 CVE-2025-1094를, GHSA-2c22-3333-4444의 논문arXiv:2502.12110을 봅니다'),
                         [('doi:10.17487/rfc9846', 'RFC 9846'), ('cve:CVE-2025-1094', 'CVE-2025-1094'), ('ghsa:GHSA-2C22-3333-4444', 'GHSA-2c22-3333-4444'), ('arxiv:2502.12110', 'arXiv:2502.12110')])
        for line in ('XRFC 9846', 'RFC 9846x', 'RFC 984612', 'CVE-2025-1094_1', 'myarXiv:2502.12110', 'GHSA-2c22-3333-44445'):
            with self.subTest(line):
                self.assertEqual(found(line), [])

    def test_examples_and_our_own_pages_are_not_sources(self):
        for address in ('https://example.com/x', 'https://docs.example.org/a?b=1', 'https://shop.test/a', 'https://api.shop.invalid', 'http://localhost:3000/x', 'http://127.0.0.1/',
                        'https://github.com/Technoetic/agentic-vault/issues', 'https://technoetic.github.io/reference-atlas/', 'https://img.shields.io/badge/a-b',
                        'https://id.gs1.org/01/09521234543213', 'https://ref.gs1.org/cbv/BizStep-shipping', 'https://ref.gs1.org/voc/Temperature'):
            with self.subTest(address):
                self.assertEqual(found(address), [])

    def test_addresses_that_only_look_like_these_are_sources(self):
        for address in ('https://myexample.com/x', 'https://example-theme.dev/x', 'https://contest.dev/x', 'https://localhost.run/docs', 'https://github.com/technoetics/tool',
                        'https://shields.io/docs', 'https://ref.gs1.org/standards/epcis'):
            with self.subTest(address):
                self.assertEqual([raw for _, raw in found(address)], [address])

    def test_only_what_the_repository_itself_says_counts(self):
        for file in ('tests/a.md', 'plugins/tool/a.md', 'vendor/a.md', 'antigravity/a.md', 'src/a.py'):
            self.assertEqual(found(PAGE, file), [], file)
        for file in ('README.md', 'docs/tests/a.md', 'CHANGELOG.MD'):
            self.assertEqual(len(found(PAGE, file)), 1, file)

    def test_every_place_is_listed_in_order(self):
        files = {'docs/b.md': [PAGE], 'README.md': ['', f'{PAGE} and {STRUCTURE}', f'({PAGE})']}
        self.assertEqual(mentions(files), {f'url:{PAGE}': [('README.md', 2, PAGE), ('README.md', 3, PAGE), ('docs/b.md', 1, PAGE)], f'url:{STRUCTURE}': [('README.md', 2, STRUCTURE)]})


if __name__ == '__main__':
    unittest.main()
