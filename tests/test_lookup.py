"""'Have we already cited this?', as the command line answers it.

tests/lookup.test.mjs asks the web app the same questions from the same fixtures.
ParityTests then compares both languages on several thousand texts.
"""
from functools import cache
import json
from pathlib import Path
import random
import re
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import reference_identity as identity
from reference_identity import canonical_key, edition_key, find_matches, fold_key, name_key


def read(path):
    return json.loads((ROOT / path).read_text(encoding='utf-8'))


CATALOG = read('data/catalog.json')
SOURCES = CATALOG['sources']
CASES = read('tests/fixtures/identity-cases.json')
EDITIONS = read('tests/fixtures/lookup-editions.json')
GROUPS = read('tests/fixtures/lookup-real-texts.json')
OLD = read('tests/fixtures/lookup-regression.json')
NAMES = read('tests/fixtures/lookup-names.json')
NASTY = read('tests/fixtures/lookup-nasty.json')
SMALL = read('tests/fixtures/lookup-small.json')
STRANGERS = read('tests/fixtures/lookup-strangers.json')
HOLDER = {key: source for source in SOURCES for key in [source['id'], *source['keys']]}
PARTICLE = re.compile(r'[a-z0-9](?:을|를|에서)\Z', re.I)


@cache
def ask(text):
    return find_matches(CATALOG, text)


def key_of(text):
    found = canonical_key(text)
    return found and found['key']


def edition_of(text):
    return edition_key(fold_key(key_of(text)))


def show(answer):
    names = [source['id'] for source in answer['matches'][:3]] + [row['title'] for row in answer['cited']]
    return ' '.join([answer['status'], answer['basis'] or '', *names])


def is_known(answer, source):
    return answer['status'] == 'known' and [row['id'] for row in answer['matches']] == [source['id']]


def is_found(answer, source):
    return answer['status'] in ('known', 'possible') and any(row is source for row in answer['matches'])


def is_first(answer, source):
    # Two cards may share one title; either may come first then.
    return is_found(answer, source) and name_key(answer['matches'][0]['title']) == name_key(source['title'])


def nasty_texts():
    """Every head with every repeated unit in every size, each with one of the tails, the shortest first."""
    return sorted([(head + (unit * (size // len(unit) + 1))[:size])[:size] + NASTY['tails'][(at + by + on) % len(NASTY['tails'])]
                   for at, unit in enumerate(NASTY['units']) for by, head in enumerate(NASTY['heads']) for on, size in enumerate(NASTY['sizes'])], key=len)


class LookupCase(unittest.TestCase):
    def all_right(self, wrong, asked):
        """Report every wrong row at once, so that one mistake does not hide the next."""
        self.assertGreater(asked, 0, 'nothing was asked')
        if wrong:
            self.fail(f'{len(wrong)} of {asked} are wrong:\n  ' + '\n  '.join(wrong[:25]))

    def ask_all(self, sources, question, fits):
        wrong = []
        for source in sources:
            text = question(source)
            if not fits(ask(text), source):
                wrong.append(f'{text!r} -> {show(ask(text))}, not {source["id"]}')
        self.all_right(wrong, len(sources))


class IdentityTests(LookupCase):
    def check_keys(self, rows):
        self.all_right([f"{row['input']!r} -> {key_of(row['input'])}, not {row['key']}" for row in rows if key_of(row['input']) != row['key']], len(rows))

    def test_every_way_of_writing_an_identifier_leads_to_its_key(self):
        self.check_keys([row for row in CASES if not PARTICLE.search(row['input'])])

    def test_a_korean_particle_after_an_identifier_is_not_part_of_it(self):
        self.check_keys([row for row in CASES if PARTICLE.search(row['input'])])

    def test_an_old_arxiv_number_with_a_subject_class_is_not_a_web_address(self):
        self.assertEqual(key_of('arXiv:math.GT/0309136'), 'arxiv:math/0309136')
        self.assertEqual(key_of('math.GT/0309136'), 'arxiv:math/0309136')

    def test_what_is_not_a_text_or_far_too_long_names_nothing(self):
        for value in (None, 25, {}, ['RFC 9846'], 'a' * 8193):
            self.assertIsNone(canonical_key(value))
        self.assertEqual(key_of('a' * 8192), 'name:' + 'a' * 8192)

    def test_editions_of_one_document_belong_together(self):
        for group in EDITIONS:
            edition = edition_of(group['same'][0])
            self.assertTrue(edition, group['same'][0])
            for text in group['same']:
                self.assertEqual(edition_of(text), edition, text)
            for text in group['other']:
                self.assertNotEqual(edition_of(text), edition, text)


class RuleCoverageTests(LookupCase):
    """Take one rule away: at least one row of the fixtures must then be answered otherwise."""

    def all_needed(self, unused, fixture):
        if unused:
            self.fail(f'no row of tests/fixtures/{fixture} needs these rules:\n  ' + '\n  '.join(unused))

    def rows_by_rule(self):
        """Which texts each rule decided, as {(name of its list, place): {text}}."""
        decided, names = {}, {id(rows): name for name, rows in identity.RULES.items()}
        texts, apply = [row['input'] for row in CASES], identity._apply

        def watch(rows, text):
            at = next((at for at, (pattern, _) in enumerate(rows) if pattern.fullmatch(text)), None)
            if at is not None:
                decided.setdefault((names[id(rows)], at), set()).add(asked)
            return apply(rows, text)

        with patch.object(identity, '_apply', watch):
            for asked in texts:
                canonical_key(asked)
        return decided

    def test_every_rule_for_keys_matters(self):
        decided, unused = self.rows_by_rule(), []
        before = {row['input']: key_of(row['input']) for row in CASES}
        for name in ('unwrap', 'links', 'texts', 'keys'):
            for at, (pattern, result) in enumerate(identity.RULES[name]):
                fewer = {**identity.RULES, name: identity.RULES[name][:at] + identity.RULES[name][at + 1:]}
                with patch.object(identity, 'RULES', fewer):
                    if all(key_of(text) == before[text] for text in decided.get((name, at), ())):
                        unused.append(f'{name}: {pattern.pattern[:90]} -> {result}')
        self.all_needed(unused, 'identity-cases.json')

    def test_every_rule_for_editions_matters(self):
        def broken():
            return any(len({edition_of(text) for text in group['same']}) > 1 or edition_of(group['same'][0]) is None
                       or edition_of(group['same'][0]) in map(edition_of, group['other']) for group in EDITIONS)

        self.assertFalse(broken())
        unused, rows = [], identity.RULES['editions']
        for at, (pattern, result) in enumerate(rows):
            with patch.object(identity, 'RULES', {**identity.RULES, 'editions': rows[:at] + rows[at + 1:]}):
                if not broken():
                    unused.append(f'{pattern.pattern[:90]} -> {result}')
        for at, (pattern, result) in enumerate(identity.DROPS):
            with patch.object(identity, 'DROPS', identity.DROPS[:at] + identity.DROPS[at + 1:]):
                if not broken():
                    unused.append(f'{pattern.pattern[:90]} -> {result}')
        self.all_needed(unused, 'lookup-editions.json')

    def test_every_tracking_parameter_matters(self):
        names = identity.read_table('identity-rules.mjs')['tracking']
        texts = [row['input'] for row in CASES if '?' in row['input']]
        before = [key_of(text) for text in texts]
        unused = []
        for name in names:
            with patch.object(identity, 'TRACKING', identity._pattern('|'.join(other for other in names if other != name))):
                if [key_of(text) for text in texts] == before:
                    unused.append(name)
        self.all_needed(unused, 'identity-cases.json')


class AnswerTests(LookupCase):
    def test_each_kind_of_answer_on_a_small_catalogue(self):
        wrong = []
        for row in SMALL['answers']:
            answer = find_matches(SMALL['catalog'], row['input'])
            wanted = ' '.join([row['status'], row['basis'] or '', *row.get('matches', []), *row.get('cited', [])])
            if show(answer) != wanted or answer['matchCount'] != len(row.get('matches', [])):
                wrong.append(f"{row['input']!r} -> {show(answer)}, not {wanted}")
        self.all_right(wrong, len(SMALL['answers']))

    def test_ordinary_words_repositories_and_iso_numbers(self):
        wrong = []
        rows = [(text, wanted) for wanted, texts in NAMES['answers'].items() for text in texts]
        for text, wanted in rows:
            answer = find_matches(NAMES['catalog'], text)
            first = [*(source['id'] for source in answer['matches']), *(row['keys'][0] for row in answer['cited']), '-'][0]
            got = f"{answer['status']} {answer['basis'] or '-'} {first}"
            if got != wanted:
                wrong.append(f'{text!r} -> {got}, not {wanted}')
        self.all_right(wrong, len(rows))

    def test_no_text_keeps_the_command_line_busy(self):
        find_matches(CATALOG, 'the index is built once')
        slow, texts = [], nasty_texts()
        for text in texts:
            # Processor time, so that a busy computer does not count; it is told in steps of 16 ms on Windows.
            start = time.process_time()
            find_matches(CATALOG, text)
            spent = time.process_time() - start
            if spent > (0.2 if len(text) < 300 else 1):
                slow.append(f'{text[:40]!r} of {len(text)} characters: {spent:.2f} s')
                # The next one may take hours: the time can double with every character.
                break
        self.all_right(slow, len(texts))

    def test_one_letter_is_forgiven_in_a_word(self):
        for first, second, same in SMALL['almostSame']:
            self.assertIs(identity.almost_same(first, second), same, (first, second))
            self.assertIs(identity.almost_same(second, first), same, (second, first))

    def test_addresses_and_numbers_are_identifiers_and_names_are_not(self):
        for text in SMALL['identifiers']:
            self.assertIs(identity.is_identifier(text), True, text)
        for text in SMALL['words']:
            self.assertIs(identity.is_identifier(text), False, text)

    def test_of_many_candidates_twenty_are_listed_and_all_are_counted(self):
        sources = [{'id': f'github:owner/tool-{at}', 'title': f'Tool {at}', 'keys': [f'github:owner/tool-{at}'], 'aliases': [],
                    'url': f'https://github.com/owner/tool-{at}'} for at in range(25)]
        answer = find_matches({'sources': sources}, 'https://github.com/owner')
        self.assertEqual((answer['status'], len(answer['matches']), answer['matchCount']), ('possible', 20, 25))

    def test_another_catalogue_is_not_answered_from_the_last_one(self):
        text = 'https://arxiv.org/abs/2502.12110'
        self.assertEqual(find_matches(SMALL['catalog'], text)['status'], 'known')
        self.assertEqual(find_matches({'sources': []}, text)['status'], 'not_found')
        self.assertEqual(find_matches({}, 'A-MEM')['status'], 'not_found')


class EveryCardTests(LookupCase):
    def test_id_address_and_keys_are_known(self):
        self.ask_all(SOURCES, lambda source: source['id'], is_known)
        self.ask_all(SOURCES, lambda source: source['url'], is_known)
        rows = [(source, key) for source in SOURCES for key in source['keys'] if not key.startswith('name:')]
        self.all_right([f'{key} -> {show(ask(key))}' for source, key in rows if not is_known(ask(key), source)], len(rows))

    def test_a_key_that_is_only_a_name_leads_to_its_card(self):
        rows = [(source, key) for source in SOURCES for key in source['keys'] if key.startswith('name:')]
        self.all_right([f"{key} -> {show(ask(key))}, not {source['id']}" for source, key in rows
                        if ask(key)['status'] != 'possible' or not is_found(ask(key), source)], len(rows))

    def test_the_title_finds_its_card_first(self):
        for write in ('{}', '"{}"', '“{},”', '{}.'):
            with self.subTest(written=write):
                self.ask_all(SOURCES, lambda source: write.format(source['title']), is_first)
        self.ask_all(SOURCES, lambda source: source['title'].lower(), is_first)

    def test_a_citation_finds_its_paper(self):
        papers = [source for source in SOURCES if source['kind'] == 'paper' and source.get('firstAuthor') and source.get('year')]
        self.ask_all(papers, lambda source: f"{source['firstAuthor']} et al. ({source['year']}). \"{source['title']}\"", is_found)

    def test_other_names_find_their_card(self):
        rows = [(source, alias) for source in SOURCES for alias in source['aliases']]
        self.all_right([f"{alias!r} does not find {source['id']}" for source, alias in rows if not is_found(ask(alias), source)], len(rows))

    def test_an_address_with_a_korean_particle_finds_its_card(self):
        self.ask_all(SOURCES, lambda source: source['url'] + '을', is_found)

    def test_an_archived_copy_leads_to_its_card(self):
        self.ask_all(SOURCES, lambda source: 'https://web.archive.org/web/20260101000000/' + source['url'], is_known)


class StrangerTests(LookupCase):
    @staticmethod
    def neighbour(key):
        """The identifier one step further: the next number, or a longer name."""
        number = re.fullmatch(r'(arxiv:\d{4}\.|doi:10\.17487/rfc|cve:CVE-\d{4}-)(\d+)', key)
        if number:
            return number[1] + str(int(number[2]) + 1).zfill(len(number[2]))
        return key + '9' if key.startswith(('github:', 'doi:')) else None

    def test_an_identifier_one_step_away_is_not_known(self):
        texts = [text for text in map(self.neighbour, HOLDER) if text]

        def holds(source, text):
            own = [source['id'], source['url'], *source['keys'], *source['aliases']]
            return fold_key(key_of(text)) in {fold_key(found['key']) for found in map(canonical_key, own) if found}

        self.all_right([f'{text} -> {show(ask(text))}' for text in texts if ask(text)['status'] == 'known' and not holds(ask(text)['matches'][0], text)], len(texts))

    def test_works_that_nobody_cited_are_never_known_and_seldom_similar(self):
        # A work that gets a card one day leaves this list.
        self.all_right([f'{text} -> {show(ask(text))}' for text in STRANGERS if ask(text)['status'] == 'known'], len(STRANGERS))
        self.assertLessEqual(sum(ask(text)['status'] != 'not_found' for text in STRANGERS), 4)


class PreviousVersionTests(LookupCase):
    def test_every_old_answer_still_leads_to_the_same_card(self):
        rows = [(card, 'known', [card]) for card in OLD['ids']]
        rows += [(text, 'known', [card]) for card, texts in OLD['known'].items() for text in texts]
        rows += [(text, 'possible', cards) for text, cards in OLD['possible'].items()]
        rows += [(text, 'not_found', []) for text in OLD['notFound']]
        wrong = []
        for text, status, cards in rows:
            answer = ask(text)
            if answer['status'] != status or not {source['id'] for source in answer['matches']}.issuperset(cards):
                wrong.append(f'{text} -> {show(answer)}, not {status} {cards}')
        self.all_right(wrong, len(rows))

    def test_the_answers_that_changed_on_purpose_are_written_down(self):
        wrong = []
        for row in OLD['changed']:
            answer = ask(row['input'])
            first = answer['matches'][0]['id'] if answer['matches'] else answer['cited'][0]['see'] if answer['cited'] else None
            if (answer['status'], first) != (row['status'], row['card']):
                wrong.append(f"{row['input']} -> {show(answer)}, not {row['status']} {row['card']}")
        self.all_right(wrong, len(OLD['changed']))


class RealTextTests(LookupCase):
    def wrong_answers(self, group):
        fits = {
            'known': lambda answer, key: is_known(answer, HOLDER[key]),
            'found': lambda answer, key: is_found(answer, HOLDER[key]) and answer['matches'][0] is HOLDER[key],
            'cited': lambda answer, title: answer['status'] == 'cited' and title in [row['title'] for row in answer['cited']],
        }
        rows = [(text, name, fits[kind]) for kind in fits for name, texts in group.get(kind, {}).items() for text in texts]
        rows += [(text, 'a citing repository', lambda answer, _: (answer['status'], answer['basis']) == ('not_found', 'citing')) for text in group.get('citing', [])]
        return [f'{text!r} -> {show(ask(text))}, not {name}' for text, name, fit in rows if not fit(ask(text), name)], len(rows)

    def test_texts_as_people_paste_them(self):
        for group in GROUPS:
            with self.subTest(group['about']):
                self.all_right(*self.wrong_answers(group))


# Texts whose handling differs easily between the languages.
ODD = ['https://ex.org/%E4%BD', 'https://ex.org/%zz', 'https://ex.org/%41%zz', 'ＲＦＣ　９８４６', 'İstanbul', 'ΣΑΣ', 'ẞ ﬁ ① ½ ²', 'https://a.b/ x', 'https://ex.org/a\u3000b', '\ufeffarXiv:2502.12110\ufeff',
       'url:https://ex.org', 'url:ftp://x', 'name:', 'name: A-MEM ', 'https://ex.org:443/x', 'http://ex.org:80/x', 'https://ex.org:99999/x', 'https://[::1]/x', 'https://ex.org?b=1&a=2&b=%20', '//ex.org/x', 'www.ex.org',
       'git+https://github.com/a/b.git', 'git://github.com/a/b.git', 'ssh://git@github.com/a/b.git', 'git@github.com:a/b', 'https://github.com/a/..', 'https://user@github.com/a/b', 'https://ko.wikipedia.org/wiki/한국어', 'doi:',
       'DOI: 10.1000/ABC).', '10.1000/a(b)c', '(see 2502.12110)', 'RFC-9849', 'rfc 9849.', 'ghsa-aaaa-bbbb-cccc', '😀 emoji title', 'e\u0301tude', 'a\u0085b', 'a\u001cb', 'a\tb', '\u200b', '٣٤', '\u180e x', 'constructor', '__proto__', '"', '\\']


@unittest.skipUnless(shutil.which('node'), 'node is not installed')
class ParityTests(LookupCase):
    @staticmethod
    def ask_app(inputs, catalog):
        """What the web app answers, from tests/parity/ask.mjs."""
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'questions.json'
            path.write_text(json.dumps({'catalog': catalog, 'inputs': inputs}), encoding='utf-8')
            run = subprocess.run([shutil.which('node'), str(ROOT / 'tests/parity/ask.mjs'), str(path)], capture_output=True, timeout=120)
        if run.returncode:
            raise AssertionError(run.stderr.decode('utf-8', 'replace'))
        return json.loads(run.stdout.decode('utf-8'))

    @staticmethod
    def answer_here(text, answer):
        found = canonical_key(text)
        folded = found and fold_key(found['key'])
        return {
            'canonical': found, 'name': name_key(text), 'identifier': identity.is_identifier(text), 'slug': identity.source_slug(text),
            'folded': folded, 'edition': folded and edition_key(folded),
            'answer': {**{name: answer[name] for name in ('status', 'key', 'basis', 'matchCount')},
                       'matches': [source['id'] for source in answer['matches']], 'cited': [row['keys'][0] for row in answer['cited']]},
        }

    def compare(self, inputs, catalog, ask_here):
        wrong = []
        for text, theirs in zip(inputs, self.ask_app(inputs, catalog), strict=True):
            ours = self.answer_here(text, ask_here(text))
            if ours != theirs:
                wrong.append(f'{text[:100]!a}: ' + '; '.join(f'{name} {theirs[name]!a} in the app, {ours[name]!a} here' for name in ours if ours[name] != theirs[name]))
        self.all_right(wrong, len(inputs))

    @staticmethod
    def bend(text, pick):
        """The same text as it might arrive after copying, cutting and typing."""
        words = text.split(' ')
        at = pick.randrange(max(1, len(text) - 1))
        return pick.choice([
            text[:at] + text[at:at + 2][::-1] + text[at + 2:], text[:at] + text[at:at + 1] + text[at:],
            text.upper(), text.lower(), text + '.', f'({text})', f'[x]({text})', f'"{text}",', f'『{text}』', text + '에서', text + '/', f'see {text} (2025)',
            text.replace('https://', 'http://www.'), text + '?utm_source=a&b=2&a=1#frag', text.replace('/', '%2F', 1), f'\u3000{text}\u200b\n',
            ' '.join(words[:max(1, len(words) // 2)]), ' '.join(words[len(words) // 2:]), text[:max(2, pick.randrange(len(text) + 1))],
            text.replace('e', '', 1), text.replace('.', ' '), text.replace(' ', '\u00a0'), f'https://web.archive.org/web/2026/{text}', f'Kim et al. (2025). {text}. Journal, 3(1).',
            f'{text} paper', f'{text} 논문을 이미 참고했나요?', f'have we cited the {text} repo', f'GitHub - {text}: a tool',
        ])

    def test_both_languages_answer_thousands_of_texts_alike(self):
        pick = random.Random(20261225)
        written = [text for source in SOURCES for text in [source['id'], source['title'], source['url'], *source['keys'], *source['aliases']]]
        written += [text for texts in OLD['known'].values() for text in texts] + [text for row in CATALOG['cited'] for text in [row['title'], *row['keys']]]
        written = list(dict.fromkeys(written))
        fixed = ODD + STRANGERS + [row['input'] for row in CASES] + [text for group in EDITIONS for texts in group.values() for text in texts]
        fixed += [text for group in GROUPS for table in group.values() if isinstance(table, dict) for texts in table.values() for text in texts]
        inputs = fixed + pick.sample(written, 2500) + [self.bend(text, pick) for text in pick.sample(written, 2500)]
        self.assertGreater(len(inputs), 5000)
        self.compare(inputs, str(ROOT / 'data/catalog.json'), ask)

    def test_both_languages_agree_on_a_small_catalogue(self):
        inputs = ODD + [row['input'] for row in SMALL['answers']] + SMALL['identifiers'] + SMALL['words'] + [text for text in nasty_texts() if len(text) < 300]
        self.compare(inputs, SMALL['catalog'], lambda text: find_matches(SMALL['catalog'], text))
        inputs = [text for texts in NAMES['answers'].values() for text in texts]
        self.compare(inputs, NAMES['catalog'], lambda text: find_matches(NAMES['catalog'], text))

    def test_a_dot_in_a_rule_means_the_same_in_both_languages(self):
        # In JavaScript the dot stops at a carriage return and at U+2028, in Python it does not.
        self.compare(['https://arxiv.org/abs/2502.12110?x=%0D', 'https://dl.acm.org/doi/10.1145/3654991?x=%E2%80%A8'], SMALL['catalog'],
                     lambda text: find_matches(SMALL['catalog'], text))


class PageAddressTests(LookupCase):
    def test_every_card_has_a_page_address_of_its_own(self):
        slugs = [identity.source_slug(source['id']) for source in SOURCES]
        self.assertEqual(len(set(slugs)), len(SOURCES))
        for slug in slugs:
            self.assertRegex(slug, r'\A(?![.-])[a-z0-9._-]{1,90}(?<![.-])\Z')

    def test_a_page_address_can_be_read_and_long_ones_end_in_a_checksum(self):
        self.assertEqual(identity.source_slug('arxiv:2502.12110'), 'arxiv-2502.12110')
        self.assertEqual(identity.source_slug('url:https://www.example.org/A/b..c/?d=1'), 'example.org-a-b.c-d-1')
        self.assertEqual(identity.source_slug('iso:15426-1'), 'iso-15426-1')
        long = [identity.source_slug(f"url:https://example.org/{'x' * 120}{end}") for end in '12']
        self.assertRegex(long[0], r'\Aexample\.org-x+-[0-9a-z]{7}\Z')
        self.assertNotEqual(*long)


if __name__ == '__main__':
    unittest.main()
