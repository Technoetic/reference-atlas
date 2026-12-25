"""Which addresses in the documents of a cited repository count as sources, and where each one stands."""
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from addresses import mentions, unregistered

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

    def test_forms_without_a_label_or_a_scheme(self):
        for line, wanted in (
                ('papers: 1703.02300 (C³), 1409.6543, 2509.06805v2와', [('arxiv:1703.02300', '1703.02300'), ('arxiv:1409.6543', '1409.6543'), ('arxiv:2509.06805', '2509.06805v2')]),
                ('three methods, astro-ph/0505431 (van Leeuwen, 2005)', [('arxiv:astro-ph/0505431', 'astro-ph/0505431')]),
                ('권한 문서(`code.claude.com/docs/en/permissions`, 읽은 판)', [('url:https://code.claude.com/docs/en/permissions', 'code.claude.com/docs/en/permissions')]),
                ('ISO/IEC 15415:2024는 ISO 15415, ISO/IEC 15426-1과 ISO-8601을', [('iso:15415', 'ISO/IEC 15415:2024'), ('iso:15415', 'ISO 15415'), ('iso:15426-1', 'ISO/IEC 15426-1'), ('iso:8601', 'ISO-8601')]),
                ('FIPS 203과 FIPS 140-3, NIST SP 800-63B-4의 요구, SP800-38D', [('doi:10.6028/nist.fips.203', 'FIPS 203'), ('doi:10.6028/nist.fips.140-3', 'FIPS 140-3'), ('doi:10.6028/nist.sp.800-63b-4', 'NIST SP 800-63B-4'), ('doi:10.6028/nist.sp.800-38d', 'SP800-38D')]),
                ('NIST IR 8547, NIST CSWP 39', [('doi:10.6028/nist.ir.8547', 'NIST IR 8547'), ('doi:10.6028/nist.cswp.39', 'NIST CSWP 39')])):
            with self.subTest(line):
                self.assertEqual(found(line), wanted)

    def test_numbers_and_names_that_only_look_like_these_are_not_sources(self):
        for line in ('v2412.10234 and 1.2412.10234', '| 1234.5678 | 2413.12345 | 2500.12345 |', '$1412.12345, €1405.1234 and 1405.1234%', '1405.12345 ms', '2509.0680', '1405.1234.5 1405.1234,5', 'since 2024.12 and 2024.12.25',
                     'docs/setup.md and src/core.io/a', './a.com/b, ~/x.dev/y, /srv/x.org/y', 'me@mail.com/x', 'node.js/npm and a.b/c', 'example.com', 'ghcr.io/owner/tool:1.30.1@sha256:a2eb396d', 'docs.example.com/a',
                     'ISO 2024 metrics, --iso2024', 'ISO 9, ISO 900100, ISO-8859x, miso 1234', 'fips=yes, FIPS 1403, OpenSSL FIPS 3.5.9, SP 800, sp 1234-5, IR 8547, --fips203x', 'cs/123456, maths/0505431, cs/05054312'):
            with self.subTest(line):
                self.assertEqual(found(line), [])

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
        for file in ('tests/a.md', 'plugins/tool/a.md', 'vendor/a.md', 'antigravity/a.md'):
            self.assertEqual(found(PAGE, file), [], file)
        for file in ('README.md', 'docs/tests/a.md', 'CHANGELOG.MD'):
            self.assertEqual(len(found(PAGE, file)), 1, file)

    def test_code_counts_for_its_numbers_only(self):
        line = f'# RFC 6265, CVE-2025-1094, FIPS 180-4 and ISO/IEC 15420: {PAGE}, 10.1145/3654991, arXiv:2502.12110'
        numbers = ['doi:10.17487/rfc6265', 'cve:CVE-2025-1094', 'doi:10.6028/nist.fips.180-4', 'iso:15420']
        for file in ('lib/a.cjs', 'kits/sql/01.sql', 'Dockerfile', 'latest/a.py'):
            self.assertEqual([key for key, _ in found(line, file)], numbers, file)
        for file in ('test/a.cjs', 'lib/tests/a.py', 'scripts/fixtures/a.json', 'dist/a.js', 'scripts/a.test.mjs', 'packages/a/dist/a.js', 'vendor/a.go', 'antigravity/a.py', 'plugins/tool/a.py'):
            self.assertEqual(found(line, file), [], file)

    def test_a_number_in_a_document_keeps_its_place_there(self):
        files = {'lib/a.cjs': ['// RFC 6265', '// RFC 6979'], 'README.md': ['', 'RFC 6265']}
        self.assertEqual(mentions(files), {'doi:10.17487/rfc6265': [('README.md', 2, 'RFC 6265')], 'doi:10.17487/rfc6979': [('lib/a.cjs', 2, 'RFC 6979')]})

    def test_a_number_that_a_release_adds_in_code_is_reported(self):
        registry = {'sources': [], 'cited': [{'keys': ['doi:10.17487/rfc6265'], 'title': 'RFC 6265'}]}
        self.assertEqual(unregistered(registry, 'node-pg-defense', {'lib/a.cjs': ['// RFC 6265', '// fixed: CVE-2025-1094']}),
                         [{'key': 'cve:CVE-2025-1094', 'raw': 'CVE-2025-1094', 'file': 'lib/a.cjs', 'line': 2, 'reason': 'unregistered'}])

    def test_the_proposals_of_another_standard_are_not_ietf_numbers(self):
        self.assertEqual(found('- the v3.2.0 delta (RFC 0034/0038/0041/0042)', 'lib/odcs.py'), [])
        self.assertEqual([key for key, _ in found('RFC 0035', 'lib/odcs.py')], ['doi:10.17487/rfc0035'])

    def test_every_place_is_listed_in_order(self):
        files = {'docs/b.md': [PAGE], 'README.md': ['', f'{PAGE} and {STRUCTURE}', f'({PAGE})']}
        self.assertEqual(mentions(files), {f'url:{PAGE}': [('README.md', 2, PAGE), ('README.md', 3, PAGE), ('docs/b.md', 1, PAGE)], f'url:{STRUCTURE}': [('README.md', 2, STRUCTURE)]})


if __name__ == '__main__':
    unittest.main()
