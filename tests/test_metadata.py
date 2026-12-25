"""What the publishers' records turn into. Nothing here opens a connection."""
import json
from pathlib import Path
import sys
import unittest
from urllib.error import HTTPError

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from metadata import clean, official


class Publishers:
    """Answers by address; anything else is a 404."""

    def __init__(self, pages):
        self.pages, self.asked = pages, []

    def __call__(self, url, accept='*/*'):
        self.asked.append(url)
        if url not in self.pages:
            raise HTTPError(url, 404, 'no', {}, None)
        page = self.pages[url]
        return page if isinstance(page, str) else json.dumps(page)


class Official(unittest.TestCase):
    def ask(self, address, pages):
        self.publishers = Publishers(pages)
        return official(address, self.publishers)

    def test_arxiv(self):
        page = ('<meta name="citation_title" content="Notes &amp; Memory in \\textsc{Agents}" /><meta name="citation_author" content="Akçay, Sarp" />'
                '<meta name="citation_author" content="Lovelace, Ada" /><meta name="citation_date" content="2025/06/24" /><meta name="citation_online_date" content="2026/01/02" />')
        for address in ('arXiv:2506.19990v2', 'https://arxiv.org/pdf/2506.19990'):
            self.assertEqual(self.ask(address, {'https://arxiv.org/abs/2506.19990': page}),
                             {'kind': 'paper', 'title': 'Notes & Memory in Agents', 'year': 2025, 'yearBasis': 'first-version', 'firstAuthor': 'Sarp Akçay', 'authorCount': 2})

    def test_doi(self):
        record = {'message': {'title': ['Metamorphic <i>Testing</i>'], 'subtitle': ['A Review'], 'published': {'date-parts': [[2018, 1, 4]]},
                              'author': [{'given': 'Tsong Yueh', 'family': 'Chen'}, {'name': 'A Group'}]}}
        self.assertEqual(self.ask('https://doi.org/10.1145/3143561', {'https://api.crossref.org/works/10.1145%2F3143561': record}),
                         {'kind': 'paper', 'title': 'Metamorphic Testing: A Review', 'year': 2018, 'yearBasis': 'published', 'firstAuthor': 'Tsong Yueh Chen', 'authorCount': 2})
        record['message'].update(subtitle=['Metamorphic testing'], author=[])
        self.assertEqual(self.ask('10.1145/3143561', {'https://api.crossref.org/works/10.1145%2F3143561': record}),
                         {'kind': 'paper', 'title': 'Metamorphic Testing', 'year': 2018, 'yearBasis': 'published'})

    def test_a_doi_that_only_datacite_knows(self):
        for creator, kind, name in (({'name': 'Hopper, Grace M.'}, 'Dataset', 'Grace M. Hopper'), ({'name': 'Tools, Inc.', 'nameType': 'Organizational'}, 'Software', 'Tools, Inc')):
            record = {'data': {'attributes': {'titles': [{'title': 'A data set'}], 'publicationYear': 2024, 'creators': [creator], 'types': {'resourceTypeGeneral': kind}}}}
            facts = self.ask('doi:10.5281/zenodo.1', {'https://api.datacite.org/dois/10.5281%2Fzenodo.1': record})
            self.assertEqual((facts['title'], facts['year'], facts['firstAuthor']), ('A data set', 2024, name))
            self.assertEqual(facts['kind'], 'project' if kind == 'Software' else 'paper')
            self.assertEqual(len(self.publishers.asked), 2)

    def test_rfc(self):
        record = {'title': 'JSON Canonicalization Scheme (JCS)', 'authors': ['A. Rundgren', 'B. Jordan, Ed.'], 'pub_date': 'June 2020'}
        expected = {'kind': 'format', 'title': 'RFC 8785: JSON Canonicalization Scheme (JCS)', 'year': 2020, 'yearBasis': 'published', 'firstAuthor': 'A. Rundgren', 'authorCount': 2,
                    'url': 'https://www.rfc-editor.org/info/rfc8785'}
        for address in ('RFC 8785', 'https://www.rfc-editor.org/rfc/rfc8785', 'https://datatracker.ietf.org/doc/html/rfc8785', '10.17487/RFC8785'):
            self.assertEqual(self.ask(address, {'https://www.rfc-editor.org/rfc/rfc8785.json': record}), expected, address)

    def test_w3c(self):
        pages = {'https://api.w3.org/specifications/vc-di-eddsa': {'title': 'Data Integrity EdDSA Cryptosuites v1.0'},
                 'https://api.w3.org/specifications/vc-di-eddsa/versions/latest': {'date': '2025-05-15'}}
        self.assertEqual(self.ask('https://www.w3.org/TR/vc-di-eddsa/', pages), {'kind': 'format', 'title': 'Data Integrity EdDSA Cryptosuites v1.0', 'year': 2025, 'yearBasis': 'published'})

    def test_github(self):
        record = {'full_name': 'EvotecIT/CodeGlyphX', 'created_at': '2026-01-08T09:21:47Z', 'html_url': 'https://github.com/EvotecIT/CodeGlyphX'}
        self.assertEqual(self.ask('https://github.com/evotecit/codeglyphx/tree/main', {'https://api.github.com/repos/evotecit/codeglyphx': record}),
                         {'kind': 'project', 'title': 'EvotecIT/CodeGlyphX', 'year': 2026, 'yearBasis': 'created', 'url': 'https://github.com/EvotecIT/CodeGlyphX'})

    def test_a_plain_page(self):
        page = '<html><head><title>\n Free guide &ndash; Example </title><script>{"datePublished": "2024-05-01"}</script></head></html>'
        self.assertEqual(self.ask('https://www.example.net/guide', {'https://www.example.net/guide': page}), {'kind': 'article', 'title': 'Free guide – Example', 'year': 2024, 'yearBasis': 'published'})
        self.assertEqual(self.ask('https://www.example.net/guide', {'https://www.example.net/guide': '<title>Guide</title>'}), {'kind': 'article', 'title': 'Guide', 'year': None})

    def test_no_answer_is_none(self):
        for address in ('arXiv:2506.19990', '10.1145/3143561', 'RFC 8785', 'https://github.com/some/tool', 'https://www.example.net/guide', 'Only a title', ''):
            with self.subTest(address):
                self.assertIsNone(self.ask(address, {}))
        self.assertIsNone(self.ask('arXiv:2506.19990', {'https://arxiv.org/abs/2506.19990': '<html>Please slow down</html>'}))


class Clean(unittest.TestCase):
    def test_what_a_reader_would_write(self):
        for given, expected in (('A  title\n over lines.', 'A title over lines'), ('Finding $\\alpha$-stable {SQL}', 'Finding α-stable SQL'), ("``Quoted'' 50\\% of R\\&D", '"Quoted" 50% of R&D'),
                                ('The $5 question', 'The $5 question'), (None, '')):
            self.assertEqual(clean(given), expected)


if __name__ == '__main__':
    unittest.main()
