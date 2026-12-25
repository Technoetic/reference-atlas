"""What the publishers' records turn into. Nothing here opens a connection."""
import json
from pathlib import Path
import sys
import time
import unittest
from unittest.mock import patch
from urllib.error import HTTPError, URLError

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import check_links
import metadata
from metadata import Asker, clean, differences, fetch, official, twins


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

    def test_cve(self):
        record = {'cveMetadata': {'datePublished': '2025-08-01T22:15:00.000Z'}, 'containers': {'cna': {'title': 'Cursor Agent is vulnerable to prompt injection'}}}
        there, page = 'https://cveawg.mitre.org/api/cve/CVE-2025-54135', {'https://www.cve.org/CVERecord?id=CVE-2025-54135': '<title>CVE Website</title>'}
        expected = {'kind': 'article', 'title': 'CVE-2025-54135 — Cursor Agent is vulnerable to prompt injection', 'year': 2025, 'yearBasis': 'published'}
        for address in ('CVE-2025-54135', 'https://nvd.nist.gov/vuln/detail/CVE-2025-54135', 'https://www.cve.org/CVERecord?id=CVE-2025-54135'):
            self.assertEqual(self.ask(address, {there: record, **page}), expected, address)
        del record['containers']['cna']['title']
        self.assertIsNone(self.ask('CVE-2025-54135', {there: record, **page}), 'the name of the site is no title')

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

    def test_the_title_of_a_drawing_is_not_the_title_of_the_page(self):
        icon = '<svg viewBox="0 0 1 1">\n<title>GitHub</title><path/></svg>'
        self.assertEqual(self.ask('https://www.example.net/guide', {'https://www.example.net/guide': f'<body>{icon}<title>Guide</title>'})['title'], 'Guide')
        self.assertEqual(self.ask('https://www.example.net/guide', {'https://www.example.net/guide': f'<body>{icon}<TITLE lang="en">Gui{icon.upper()}de</TITLE>{icon}'})['title'], 'Guide')
        self.assertIsNone(self.ask('https://www.example.net/guide', {'https://www.example.net/guide': f'<body>{icon}'}))

    def test_a_page_full_of_tags_that_never_end_is_read_in_time(self):
        for tag in ('<svg', '<svg ', '<svg>', '<title', '<title>', '<title><svg>', '</title><title>', '<title><', '"datePublished" ', '"article:published_time" ', '<'):
            for page in (tag * (1_000_000 // len(tag)), '<title>' + tag * (1_000_000 // len(tag)) + '</title>'):
                with self.subTest(tag, closed=page.endswith('</title>')):
                    start = time.perf_counter()
                    self.ask('https://www.example.net/guide', {'https://www.example.net/guide': page})
                    self.assertLess(time.perf_counter() - start, 3)

    def test_no_answer_is_none(self):
        for address in ('arXiv:2506.19990', '10.1145/3143561', 'RFC 8785', 'https://github.com/some/tool', 'https://www.example.net/guide', 'Only a title', ''):
            with self.subTest(address):
                self.assertIsNone(self.ask(address, {}))
        self.assertIsNone(self.ask('arXiv:2506.19990', {'https://arxiv.org/abs/2506.19990': '<html>Please slow down</html>'}))


# What the services gave on 2026-12-25, cut to the fields that are read.
NOREC = 'Detecting Optimization Bugs in Database Engines via Non-Optimizing Reference Engine Construction'
SCHOLAR = 'https://api.semanticscholar.org/graph/v1/paper/{}?fields=title,externalIds'
RECORDED = {
    'https://arxiv.org/abs/2007.08292': f'<meta name="citation_title" content="{NOREC}" /><meta name="citation_author" content="Rigger, Manuel" /><meta name="citation_author" content="Su, Zhendong" />'
                                        '<meta name="citation_doi" content="10.1145/3368089.3409710" /><meta name="citation_date" content="2020/07/16" />',
    'https://api.crossref.org/works/10.1145%2F3368089.3409710': {'message': {'title': [NOREC.capitalize()], 'published': {'date-parts': [[2020, 11, 8]]}, 'author': [{'given': 'Manuel', 'family': 'Rigger'}, {'given': 'Zhendong', 'family': 'Su'}]}},
    SCHOLAR.format('ARXIV:2007.08292'): {'externalIds': {'ArXiv': '2007.08292', 'DOI': '10.1145/3368089.3409710'}, 'title': NOREC.capitalize()},
    SCHOLAR.format('DOI:10.1145/3368089.3409710'): {'externalIds': {'ArXiv': '2007.08292', 'DOI': '10.1145/3368089.3409710'}, 'title': NOREC.capitalize()},
    'https://api.openalex.org/works/doi:10.1145/3368089.3409710?select=title,locations': {'title': NOREC, 'locations': [
        {'landing_page_url': 'https://doi.org/10.1145/3368089.3409710'}, {'landing_page_url': 'http://arxiv.org/abs/2007.08292'}, {'landing_page_url': 'https://doi.org/10.1000/joined-by-mistake'}, {'landing_page_url': None}]}}
ARXIV, DOI = 'arxiv:2007.08292', 'doi:10.1145/3368089.3409710'


class Twins(unittest.TestCase):
    def test_each_service_alone_is_enough(self):
        def without(*parts):
            return Publishers({url: page for url, page in RECORDED.items() if not any(part in url for part in parts)})
        no_journal = {**RECORDED, 'https://arxiv.org/abs/2007.08292': RECORDED['https://arxiv.org/abs/2007.08292'].replace('citation_doi', 'nothing')}
        for key, twin, get in ((ARXIV, DOI, without('semanticscholar')), (ARXIV, DOI, Publishers(no_journal)), (DOI, ARXIV, without('openalex')), (DOI, ARXIV, without('semanticscholar'))):
            with self.subTest(key):
                (found, title), = twins([key], get)
                self.assertEqual(found, twin)
                self.assertTrue(metadata.same_title(title, NOREC))

    def test_a_silent_publisher_does_not_hide_a_number(self):
        get = Publishers({url: page for url, page in RECORDED.items() if 'crossref' not in url})
        (found, title), = twins([ARXIV], get)
        self.assertEqual((found, metadata.same_title(title, NOREC)), (DOI, True))

    def test_no_question_when_both_numbers_are_there_or_nobody_answers(self):
        get = Publishers(RECORDED)
        self.assertEqual((twins([ARXIV, DOI], get), get.asked), ([], []))
        self.assertEqual(twins(['github:some/tool'], get), [])
        self.assertEqual(twins([ARXIV], Publishers({})), [])

    def test_a_title_that_differs_is_given_as_it_is(self):
        other = {**RECORDED, 'https://api.crossref.org/works/10.1145%2F3368089.3409710': {'message': {'title': ['Another paper']}}}
        self.assertEqual(twins([ARXIV], Publishers(other)), [(DOI, 'Another paper')])
        self.assertFalse(metadata.same_title('Another paper', NOREC))


class Differences(unittest.TestCase):
    CARD = {'id': ARXIV, 'kind': 'paper', 'title': NOREC, 'url': 'https://arxiv.org/abs/2007.08292', 'year': 2020, 'yearBasis': 'first-version', 'firstAuthor': 'Manuel Rigger', 'authorCount': 2, 'keys': [ARXIV, DOI]}

    def told(self, pages=RECORDED, **change):
        return differences({**self.CARD, **change}, Publishers(pages))

    def test_a_typing_error_is_told(self):
        self.assertEqual(self.told(), [])
        for field, wrong, right in (('year', 2012, 2020), ('firstAuthor', 'Manuel Riger', 'Manuel Rigger'), ('authorCount', 3, 2), ('title', 'Detecting Optimisation Bugs', NOREC)):
            with self.subTest(field):
                self.assertEqual(self.told(**{field: wrong}), [(field, wrong, right)])
        self.assertEqual(self.told(keys=[ARXIV]), [('keys', None, DOI)])
        self.assertIsNone(self.told({}))

    def test_the_name_of_the_site_is_no_difference(self):
        page = {'https://www.example.net/guide': '<title>Free guide | Example Net</title>'}
        card = {'id': 'url:https://www.example.net/guide', 'kind': 'article', 'title': 'Free guide', 'url': 'https://www.example.net/guide', 'year': None, 'keys': ['url:https://example.net/guide'], 'aliases': []}
        self.assertEqual(differences(card, Publishers(page)), [])
        self.assertEqual(differences({**card, 'title': 'Example Net — Free guide'}, Publishers(page)), [])
        self.assertEqual(differences({**card, 'title': 'Free giude'}, Publishers(page)), [('title', 'Free giude', 'Free guide | Example Net')])
        self.assertEqual(differences({**card, 'title': 'A guide for nothing', 'aliases': ['Free guide - Example Net']}, Publishers(page)), [])

    def test_the_number_of_a_standard_is_no_difference(self):
        page = {'https://api.crossref.org/works/10.6028%2Fnist.fips.203': {'message': {'title': ['Module-lattice-based key-encapsulation mechanism standard'], 'published': {'date-parts': [[2024, 8, 13]]}, 'author': [{'name': 'NIST'}]}}}
        card = {'id': 'url:https://csrc.nist.gov/publications/detail/fips/203/final', 'kind': 'format', 'title': 'NIST FIPS 203: Module-Lattice-Based Key-Encapsulation Mechanism Standard', 'url': 'https://csrc.nist.gov/publications/detail/fips/203/final',
                'year': 2024, 'yearBasis': 'published', 'firstAuthor': 'NIST', 'authorCount': 1, 'keys': ['doi:10.6028/nist.fips.203'], 'aliases': []}
        self.assertEqual(differences(card, Publishers(page)), [])
        self.assertEqual([field for field, *_ in differences({**card, 'title': 'NIST FIPS 203: Module-Lattice Signature'}, Publishers(page))], ['title'])

    def test_a_page_with_a_repository_is_asked_about_itself(self):
        pages = {'https://www.example.net/spec': '<title>Example Specification</title>',
                 'https://api.github.com/repos/example/spec': {'full_name': 'example/spec', 'created_at': '2024-01-08T09:21:47Z', 'html_url': 'https://github.com/example/spec'}}
        card = {'id': 'url:https://www.example.net/spec', 'kind': 'format', 'title': 'Example Specification', 'url': 'https://www.example.net/spec', 'year': 2025, 'keys': ['url:https://www.example.net/spec', 'github:example/spec'], 'aliases': []}
        self.assertEqual(differences(card, Publishers(pages)), [])
        self.assertEqual([field for field, *_ in differences({**card, 'kind': 'project'}, Publishers(pages))], ['title', 'year', 'url'])

    def test_a_repository_that_moved_is_told(self):
        page = {'https://api.github.com/repos/old/tool': {'full_name': 'other/tool', 'created_at': '2024-01-08T09:21:47Z', 'html_url': 'https://github.com/other/tool'}}
        card = {'id': 'github:old/tool', 'kind': 'project', 'title': 'old/tool', 'url': 'https://github.com/old/tool', 'year': 2024, 'yearBasis': 'created', 'keys': ['github:old/tool']}
        self.assertEqual([field for field, *_ in differences(card, Publishers(page))], ['title', 'url'])


class Clock:
    def __init__(self):
        self.now = 0

    def monotonic(self):
        return self.now

    def sleep(self, seconds):
        self.now += seconds


class Asking(unittest.TestCase):
    def ask(self, replies, urls):
        clock, asked = Clock(), []

        def get(url, accept):
            asked.append((clock.now, url))
            reply = replies[url].pop(0) if isinstance(replies.get(url), list) else replies.get(url, 404)
            if isinstance(reply, int):
                raise HTTPError(url, reply, 'no', {}, None)
            return reply
        asker, answers = Asker(get, clock), []
        for url in urls:
            try:
                answers.append(asker(url))
            except URLError as error:
                answers.append(getattr(error, 'code', None))
        return answers, asked, dict(asker.unanswered)

    def test_a_host_gets_its_pause_and_no_question_twice(self):
        one, two = 'https://arxiv.org/abs/1', 'https://arxiv.org/abs/2'
        answers, asked, unanswered = self.ask({one: 'a', two: 'b'}, [one, two, one])
        self.assertEqual((answers, [at for at, _ in asked], unanswered), (['a', 'b', 'a'], [0, check_links.pause_of('arxiv.org')], {}))

    def test_too_many_requests_is_asked_again_later(self):
        url = 'https://api.example.org/1'
        answers, asked, unanswered = self.ask({url: [429, 'a']}, [url])
        self.assertEqual((answers, len(asked), unanswered), (['a'], 2, {}))
        self.assertGreaterEqual(asked[1][0], 10)

    def test_a_host_that_keeps_refusing_is_left_alone_and_counted(self):
        urls = [f'https://closed.example.org/{number}' for number in range(6)]
        answers, asked, unanswered = self.ask({url: 403 for url in urls}, urls)
        self.assertEqual((answers, len(asked), unanswered), ([403, 403, 403, None, None, None], 3, {'closed.example.org': 6}))
        self.assertEqual(self.ask({}, urls)[2], {}, 'a page that is not there is an answer')


class Fetching(unittest.TestCase):
    """The real fetch() with a stand-in for the connection, so that nothing leaves the computer."""

    def fetch(self, url, replies):
        asked = []

        class Reply:
            def __init__(self, status, location=None, body=b''):
                self.status, self.location, self.body, self.reason, self.headers = status, location, body, '', {}

            def getheader(self, name):
                return self.location if name == 'Location' else None

            def read(self, limit):
                return self.body

            def __enter__(self):
                return self

            def __exit__(self, *_):
                pass

        class Connection:
            def __init__(self, host, timeout, context):
                self.host = host

            def request(self, method, target, headers):
                asked.append((method, f'https://{self.host}{target}', headers.get('Authorization')))

            def getresponse(self):
                return Reply(*replies(asked[-1][1]))

            def close(self):
                pass
        with patch.object(metadata, 'PublicHTTPS', Connection), patch.dict('os.environ', {'GH_TOKEN': 'secret'}):
            try:
                return fetch(url), asked
            except (ValueError, URLError) as error:
                return error, asked

    def test_no_address_leads_into_the_local_network(self):
        for inside in ('http://192.168.0.5/', 'https://10.0.0.1/admin', 'https://localhost/', 'https://printer.local/', 'https://example.org:8443/', 'http://example.org/plain'):
            with self.subTest(inside):
                error, asked = self.fetch('https://example.org/jump', lambda url: (302, inside))
                self.assertIsInstance(error, check_links.UnsafeAddress)
                self.assertEqual(len(asked), 1)
                self.assertEqual(self.fetch(inside, None)[1], [])
                self.assertIsNone(official(inside.replace('http:', 'https:').replace('https://example.org/plain', 'https://localhost/x'), fetch))

    def test_five_redirects_and_no_more(self):
        def hops(most):
            def reply(url):
                at = int(url.rsplit('/', 1)[1])
                return (302, f'/{at + 1}') if at < most else (200, None, b'<title>Here</title>')
            return reply
        self.assertEqual(self.fetch('https://example.org/0', hops(5))[0], '<title>Here</title>')
        error, asked = self.fetch('https://example.org/0', hops(6))
        self.assertIsInstance(error, URLError)
        self.assertEqual(len(asked), 6)

    def test_the_token_goes_to_the_api_of_github_only(self):
        _, asked = self.fetch('https://api.github.com/repos/a/b', lambda url: (301, 'https://example.org/b') if 'api.github' in url else (200, None, b'x'))
        self.assertEqual([token for *_, token in asked], ['Bearer secret', None])


class Clean(unittest.TestCase):
    def test_what_a_reader_would_write(self):
        for given, expected in (('A  title\n over lines.', 'A title over lines'), ('Finding $\\alpha$-stable {SQL}', 'Finding α-stable SQL'), ("``Quoted'' 50\\% of R\\&D", '"Quoted" 50% of R&D'),
                                ('The $5 question', 'The $5 question'), ('If a < b, <i>then</i> c', 'If a < b, then c'), (None, '')):
            self.assertEqual(clean(given), expected)


if __name__ == '__main__':
    unittest.main()
