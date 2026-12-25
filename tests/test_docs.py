"""The documents against the code: what they list exists, and what exists is listed."""
import json
from pathlib import Path
import re
import sys
import unittest
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from build_catalog import COLUMNS
from check_references import ANSWERS, answer
from reference_identity import OWNER, REPOSITORY_LIST, read_table

WORDS = read_table('words.mjs')
READMES = 'README.md', 'README.ko.md'
DOCUMENTS = [*READMES, 'AGENTS.md', 'RESEARCH_POLICY.md', 'SECURITY.md', 'docs/data.md', 'docs/art-studio.md']
PROJECT = f'https://github.com/{OWNER}/reference-atlas'
LINK = re.compile(r'\]\(([^)\s]+)\)')


def read(name):
    return (ROOT / name).read_text(encoding='utf-8')


def tables(text, heading):
    """The tables below a heading, each a list of rows, each a list of cells. The heads are left out."""
    lines = text.splitlines()
    below = lines[lines.index(heading) + 1:]
    end = next((at for at, line in enumerate(below) if line.startswith('#')), len(below))
    blocks = '\n'.join(below[:end]).strip().split('\n\n')
    return [[[cell.strip() for cell in line.strip('|').split('|')] for line in block.splitlines()[2:]] for block in blocks if block.startswith('|')]


def first_cells(text, heading):
    """The names in the first column of the first table below a heading."""
    return [name for row in tables(text, heading)[0] for name in re.findall(r'`([^`]+)`', row[0])]


def anchors(text):
    return {re.sub(r'[^\w\- ]', '', title.lower()).replace(' ', '-') for title in re.findall(r'^#+ (.+)$', text, re.M)}


class Readmes(unittest.TestCase):
    def test_both_name_every_repository_and_no_other(self):
        for name in READMES:
            listed = re.findall(r'^\| \[([^\]]+)\]\(([^)]+)\) \|', read(name), re.M)
            self.assertEqual(listed, [(row['label'], f"https://github.com/{OWNER}/{row['slug']}") for row in REPOSITORY_LIST], name)

    def test_both_explain_every_answer_of_the_command(self):
        for name in READMES:
            answers = re.findall(r'^\| `(\w+)` \|', read(name), re.M)
            self.assertEqual(answers, list(ANSWERS), name)
        policy = re.findall(r'^\| `(\w+)` \|', read('RESEARCH_POLICY.md'), re.M)
        self.assertEqual(policy, list(ANSWERS))

    def test_both_say_the_same_in_the_same_order(self):
        english, korean = map(read, READMES)
        for part in (r'^```sh\n(.*?)^```', r'^(#+) ', r'^(\|)', r'^(- )'):
            self.assertEqual(*(re.findall(part, text, re.M | re.S) for text in (english, korean)), part)
        self.assertEqual(*(sorted(set(LINK.findall(text)) - {*READMES}) for text in (english, korean)))

    def test_every_status_of_a_use_is_named(self):
        for row in WORDS['statuses'].values():
            self.assertIn(row['label'], read('README.ko.md'))


class DataFormat(unittest.TestCase):
    text = read('docs/data.md')
    catalog = json.loads(read('data/catalog.json'))

    def test_every_field_is_explained_and_every_explained_field_exists(self):
        uses = [use for source in self.catalog['sources'] for use in source['uses']]
        for heading, rows in (('## catalog.json', [self.catalog]), ('### A source', self.catalog['sources']), ('### A use', uses)):
            self.assertEqual(sorted(first_cells(self.text, heading)), sorted({name for row in rows for name in row}), heading)
        for name in {name for use in uses for row in use['evidence'] for name in row} | {name for row in self.catalog['cited'] for name in row}:
            self.assertIn(f'`{name}', self.text)

    def test_every_value_of_a_fixed_list_is_explained(self):
        statuses = tables(self.text, '### A use')[1]
        self.assertEqual([row[:2] for row in statuses], [[f'`{name}`', row['label']] for name, row in WORDS['statuses'].items()])
        self.assertEqual(first_cells(self.text, '### A row in `cited`'), list(WORDS['reasons']))
        for name in [*WORDS['kinds'], *WORDS['years'], *(row['id'] for row in REPOSITORY_LIST)]:
            self.assertIn(f'`{name}`', self.text)

    def test_every_column_is_explained(self):
        self.assertEqual(sorted(first_cells(self.text, '## catalog.csv')), sorted(COLUMNS))

    def test_every_part_of_an_answer_is_explained(self):
        heading = '## Answers of the command line'
        self.assertEqual(first_cells(self.text, heading), list(answer(self.catalog, 'A-MEM')))
        examples = json.loads(read('tests/fixtures/lookup-small.json'))['answers']
        self.assertEqual({row[0] for row in tables(self.text, heading)[1]}, {f"`{row['basis']}`" for row in examples if row['basis']})


class Links(unittest.TestCase):
    def test_links_between_files_lead_somewhere(self):
        for name in DOCUMENTS:
            for target in LINK.findall(read(name)):
                if urlsplit(target).scheme:
                    continue
                file, _, anchor = target.partition('#')
                path = (ROOT / name).parent / file if file else ROOT / name
                self.assertTrue(path.exists(), f'{name} -> {target}')
                if anchor:
                    self.assertIn(anchor, anchors(path.read_text(encoding='utf-8')), f'{name} -> {target}')

    def test_files_and_commands_that_are_named_exist(self):
        for name in DOCUMENTS:
            text = read(name)
            for path in re.findall(r'(?<![\w/.<-])((?:scripts|src|data|docs|tests|styles|media)/[\w./-]*\w/?)(?![\w<…])', text):
                self.assertTrue((ROOT / path).exists(), f'{name}: {path}')
            for tool, command in re.findall(r'(scripts/\w+\.py) ([a-z]+)\b', text):
                self.assertTrue(f"'{command}'" in read(tool), f'{name}: {tool} has no {command}')

    def test_nothing_local_or_personal_is_written(self):
        for name in [*DOCUMENTS, 'CITATION.cff', *(str(path.relative_to(ROOT)) for path in (ROOT / '.github').rglob('*.yml'))]:
            self.assertNotRegex(read(name), r'(?i)\b[A-Z]:[\\/](?!/)|/(?:Users|home)/|[\w.]+@(?!users\.noreply\.github\.com)[\w-]+\.[a-z]{2,}(?!/)', name)


class Forms(unittest.TestCase):
    """The app opens the form for mistakes with the source filled in, so both must use the same names."""

    def test_the_app_and_the_form_agree(self):
        address = re.search(r"template: '([\w.-]+)'.*?(\w+): source\.id", read('src/screens/util.mjs'), re.S)
        form = read(f'.github/ISSUE_TEMPLATE/{address[1]}')
        self.assertRegex(form, rf'- type: input\n    id: {address[2]}\n')

    def test_every_form_has_what_github_asks_for(self):
        forms = [path for path in (ROOT / '.github/ISSUE_TEMPLATE').glob('*.yml') if path.name != 'config.yml']
        self.assertTrue(forms)
        for path in forms:
            text = path.read_text(encoding='utf-8')
            for key in ('name', 'description', 'title', 'body'):
                self.assertRegex(text, rf'(?m)^{key}:', path.name)
            fields = re.findall(r'^    id: (\w+)$', text, re.M)
            self.assertEqual(len(fields), text.count('- type: '), path.name)
            self.assertEqual(len(fields), len(set(fields)), path.name)


if __name__ == '__main__':
    unittest.main()
