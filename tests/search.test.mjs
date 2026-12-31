// The search box, the filters, the order and the pages of the list. Small catalogues
// show each rule; the real one is used only for what must hold for every card.
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import { LIST_SIZE, PAGE_SIZE, canonicalTag, explainMatch, filterSources, releaseId, sourcePage } from '../src/core/catalog.mjs';
import { plainExcerpt } from '../src/core/excerpt.mjs';
import { canonicalPlugin, repositoryURL } from '../src/core/plugins.mjs';
import { nameKey } from '../src/core/identity.mjs';
import { KINDS } from '../src/core/labels.mjs';
import { releases } from '../src/core/release-index.mjs';
import { searchSources } from '../src/core/search.mjs';
import groups from '../src/core/search-words.mjs';
import { catalogKindCounts, catalogStats } from '../src/screens/util.mjs';

const catalog = JSON.parse(await readFile(new URL('../data/catalog.json', import.meta.url), 'utf8'));

const line = (excerpt, file = 'docs/notes.md') => ({ file, line: 1, excerpt });
const use = (plugin, more = {}) => ({ plugin, status: 'background', purpose: '', evidence: [], ...more });
const quoted = excerpt => [use('agentic-vault', { evidence: [line(excerpt)] })];

let made = 0;
function card(title, more = {}) {
  made += 1;
  const id = `url:https://example.org/${made}`;
  return { id, kind: 'paper', title, url: id.slice(4), keys: [id], aliases: [], tags: [], summary: '', year: 2024, uses: [use('agentic-vault')], ...more };
}

const titles = rows => rows.map(source => source.title);
const search = (sources, query) => titles(filterSources({ sources }, { query }));
const pick = (sources, options) => titles(filterSources({ sources }, options));

// ---- words

test('a word in one language finds the cards written in the other', () => {
  const pairs = {
    '기억': 'A Memory for Language Agents',
    'memory': '에이전트의 장기 기억',
    '행 수준 보안': 'Row Security Policies in Practice',
    'row level security': '행 수준 보안을 시험하는 법',
    'RLS': 'Row Security Policies in Practice',
    '프롬프트 인젝션': 'Defending against Prompt Injection',
    'prompt injection': '프롬프트 주입을 막는 법',
    '양자내성암호': 'A PQC Migration Guide',
    'post-quantum': '양자내성암호 전환 안내',
    '재정렬': 'Reranking Passages',
    'barcode': '바코드 인쇄 검사',
    '공급망 보안': 'Supply Chain Security for Packages',
  };
  for (const [query, title] of Object.entries(pairs)) {
    assert.deepEqual(search([card('Something else'), card(title)], query), [title], query);
  }
});

test('every word of a row of the word table finds a card written with any other word of that row', () => {
  const missed = groups.flatMap(group => group.flatMap(word => group
    .filter(other => !search([card(`Xyz ${other} zyx`)], word).length)
    .map(other => `${word} -> ${other}`)));
  assert.deepEqual(missed, []);
});

const PLACES = {
  '제목': { title: 'Quokka census' },
  '주제': { tags: ['Quokka'] },
  '요약': { summary: 'It counts each quokka once.' },
  '다른 이름': { aliases: ['Quokka'] },
  '식별자': { url: 'https://example.org/quokka' },
  '저자': { firstAuthor: 'Quokka' },
  '쓰임 · Agentic Vault': { uses: [use('agentic-vault', { purpose: 'names the quokka test' })] },
  '인용 파일': { uses: [use('agentic-vault', { evidence: [line('a line', 'docs/quokka.md')] })] },
  '인용문': { uses: quoted('as the quokka paper says') },
};
const ON_THE_CARD = ['제목', '주제', '요약'];

test('a loan word finds the cards that hold the term, with or without a space', () => {
  const pairs = {
    '시맨틱 레이어': 'A Semantic Layer for Metrics',
    '시맨틱레이어': 'A Semantic Layer for Metrics',
    '의미 계층': 'A Semantic Layer for Metrics',
    '데이터매트릭스': 'Reading Data Matrix Symbols',
    '데이터 매트릭스': 'Reading DataMatrix Symbols',
    'Data Matrix': '데이터매트릭스 판독',
    '뮤테이션 테스팅': 'Mutation Testing in Practice',
    '펑션 콜링': 'Function Calling Benchmarks',
    '소프트웨어 자재 명세서': 'An SBOM Format',
    '클로드 코드 훅': 'Claude Code Hooks',
    '머클트리': 'Merkle Tree Certificates',
  };
  for (const [query, title] of Object.entries(pairs)) {
    assert.deepEqual(search([card('A Matrix of Data Layers for Trees'), card(title)], query), [title], query);
  }
});

test('one and many, a short form and the full form are the same word', () => {
  const pairs = { 'dependencies': 'A Dependency Graph', 'classes': 'Class Files', 'hooks': 'A Git Hook', 'databases': 'A Database Paper', 'CTE': 'Common Table Expressions' };
  for (const [query, title] of Object.entries(pairs)) assert.deepEqual(search([card('Something else'), card(title)], query), [title], query);
});

test('a Korean word that no table holds is found with and without its space', () => {
  const [apart, joined] = ['초전도 자석의 냉각', '초전도자석의 냉각'];
  assert.deepEqual(search([card('자석 놀이'), card(apart)], '초전도자석'), [apart]);
  assert.deepEqual(search([card('자석 놀이'), card(joined)], '초전도 자석'), [joined]);
});

test('a middle dot separates words', () => {
  const title = 'The Context Window as Memory';
  for (const query of ['기억·맥락', '기억ㆍ맥락', 'memory・context']) assert.deepEqual(search([card('Memory alone'), card(title)], query), [title], query);
});

test('a short word of the table is not found inside another word', () => {
  assert.deepEqual(search([card('허락과 누락'), card('A Lock Table'), card('Block Storage')], '잠금'), ['A Lock Table']);
  assert.deepEqual(search([card('Logic and Catalogues'), card('Server Logs')], '로그'), ['Server Logs']);
});

test('the words around a name in a question of a reader do not count', () => {
  for (const query of ['Raft 이미 참고했나?', 'Raft 참고했을까', 'when does it use Raft']) assert.deepEqual(search([card('Something else'), card('Raft')], query), ['Raft'], query);
});

test('a word is found in every text of a card, and the reader is told where when the card does not show it', () => {
  for (const [place, more] of Object.entries(PLACES)) {
    const wanted = card('Plain work', more);
    assert.deepEqual(filterSources({ sources: [card('Other work'), wanted] }, { query: 'QUOKKA' }), [wanted], place);
    const hint = explainMatch(wanted, 'quokka');
    if (ON_THE_CARD.includes(place)) assert.equal(hint, null, place);
    else {
      assert.equal(hint?.field, place);
      assert.match(hint.text, /quokka/i, place);
    }
  }
});

test('the kind of a card can be searched by its label in either language', () => {
  const sources = [card('One'), card('Two', { kind: 'project' }), card('Three', { kind: 'article' }), card('Four', { kind: 'format' })];
  for (const [query, title] of Object.entries({ '논문': 'One', 'paper': 'One', '오픈소스': 'Two', 'open source': 'Two', '문서·기사': 'Three', '규격': 'Four' })) {
    assert.deepEqual(search(sources, query), [title], query);
    assert.equal(explainMatch(sources.find(source => source.title === title), query), null, query);
  }
});

test('all words are required, in any order and either language', () => {
  const sources = [card('Memory hardware'), card('Agent tools'), card('Agent memory survey')];
  for (const query of ['agent memory', 'memory agent', 'Memory, AGENT', '에이전트 기억', '기억 agent']) {
    assert.deepEqual(search(sources, query), ['Agent memory survey'], query);
  }
  assert.deepEqual(search(sources, 'memory').sort(), ['Agent memory survey', 'Memory hardware']);
});

test('the words may stand in different texts of one card', () => {
  const sources = [
    card('Raft', { summary: '합의 알고리즘', tags: ['분산 시스템'], uses: quoted('the leader election timeout') }),
    card('Raft for beginners'),
  ];
  assert.deepEqual(search(sources, 'raft 합의 timeout'), ['Raft']);
});

test('Korean particles and words that only join a question do not stand in the way', () => {
  const sources = [card('Agent memory'), card('Defending against Prompt Injection'), card('Something else')];
  for (const query of ['에이전트의 기억을', '에이전트와 기억에 대한 자료', 'the memory of an agent']) {
    assert.deepEqual(search(sources, query), ['Agent memory'], query);
  }
  assert.deepEqual(search(sources, '프롬프트 인젝션을 막는 방법'), ['Defending against Prompt Injection']);
  assert.deepEqual(search([card('The Raft paper'), card('Paxos')], 'the'), ['The Raft paper']);
});

test('a Korean particle after a Latin word does not stand in the way either', () => {
  const pairs = { 'SBOM을': 'SBOM', 'agent의 memory는': 'Agent memory', 'SHACL이란': 'SHACL', 'PostgreSQL에서 권한': 'PostgreSQL 권한', 'BM25와': 'BM25', 'ML-KEM을': 'mlkem-native' };
  const missed = Object.entries(pairs).filter(([query, title]) => search([card(title), card('Something else')], query)[0] !== title);
  assert.deepEqual(missed, []);
});

test('a name with a hyphen, a space or neither is the same name', () => {
  const sources = [card('ML-KEM in practice'), card('mlkem-native', { kind: 'project' }), card('ML-DSA in practice')];
  for (const query of ['ML-KEM', 'mlkem', 'ml-kem', 'ＭＬ－ＫＥＭ']) {
    assert.deepEqual(search(sources, query).sort(), ['ML-KEM in practice', 'mlkem-native'], query);
  }
  assert.ok(search(sources, 'ml kem').includes('ML-KEM in practice'));
});

test('one wrong letter still finds the word, unless a card holds it as written', () => {
  assert.deepEqual(search([card('Reranker models'), card('Raft')], 'rerankr'), ['Reranker models']);
  assert.deepEqual(search([card('Attention is all you need'), card('Raft')], 'atention'), ['Attention is all you need']);
  assert.deepEqual(search([card('Attention is all you need'), card('Notes', { summary: 'The word atention is misspelt.' })], 'atention'), ['Notes']);
  assert.deepEqual(search([card('Raft')], 'rift'), [], 'short words have too many neighbours');
});

test('a misspelt title finds its card before cards that hold only some of its words', () => {
  const sources = [card('Memory for agents'), card('Agentic Memory for LLM Agents'), card('LLM serving')];
  assert.equal(search(sources, 'Agentik Memry for LLM Agents')[0], 'Agentic Memory for LLM Agents');
});

test('an address or a number finds its card and no other', () => {
  const paper = card('A-MEM', { id: 'arxiv:2502.12110', url: 'https://arxiv.org/abs/2502.12110', keys: ['arxiv:2502.12110'] });
  const sources = [card('Quotes it', { uses: quoted('see arXiv:2502.12110 for the method') }), paper];
  for (const query of ['https://arxiv.org/pdf/2502.12110v7.pdf', 'arXiv:2502.12110', '2502.12110', 'arxiv:2502.12110']) {
    assert.deepEqual(search(sources, query), ['A-MEM'], query);
  }
  assert.deepEqual(search(sources, 'https://arxiv.org/abs/2502.12111'), []);
});

test('with words around a number its card comes first, then the cards that hold all of them', () => {
  const sources = [
    card('Handshake notes', { uses: quoted('the handshake of RFC 9846 in three steps') }),
    card('Handshakes in general'),
    card('TLS 1.3', { id: 'doi:10.17487/rfc9846', keys: ['doi:10.17487/rfc9846'] }),
  ];
  assert.deepEqual(search(sources, 'RFC 9846 handshake'), ['TLS 1.3', 'Handshake notes']);
  assert.deepEqual(search(sources, 'RFC 9846 의 핸드셰이크'), ['TLS 1.3']);
});

test('of a pasted page only the first forty words count', () => {
  const words = Array.from({ length: 40 }, (_word, at) => `word${at}x`);
  const sources = [card(words.join(' ')), card('Something else')];
  const partial = query => searchSources({ sources }, query.join(' ')).partial;
  assert.deepEqual([partial(words), partial([...words, 'nowhere']), partial([...words.slice(1), 'nowhere'])], [false, false, true]);
});

test('the search box takes text, not patterns, and only blanks select everything', () => {
  const sources = [card('Raft'), card('Paxos')];
  for (const query of ['.*', 'r.ft', '[a-z]', '(', '\\', '%', '😀', 'nothing here']) assert.deepEqual(search(sources, query), [], query);
  for (const query of ['', '   ', '\n']) assert.deepEqual(search(sources, query), ['Paxos', 'Raft'], JSON.stringify(query));
});

// ---- some of the words

const PARTLY = [card('Agent memory survey'), card('Memory hardware'), card('Raft', { uses: quoted('an agent, a memory and a benchmark') })];

test('when no card holds every word, the nearest ones are shown and marked', () => {
  const rows = filterSources({ sources: PARTLY }, { query: 'agent memory zebra' });
  assert.deepEqual(titles(rows), ['Agent memory survey'], 'words in a quotation count for less');
  assert.equal(rows.partial, true);
  const half = filterSources({ sources: PARTLY }, { query: 'agent memory zebra quokka' });
  assert.deepEqual([titles(half), half.partial], [['Agent memory survey'], true]);
});

test('one word of three is too little to show anything', () => {
  const rows = filterSources({ sources: PARTLY }, { query: 'hardware zebra quokka' });
  assert.deepEqual(titles(rows), []);
  assert.ok(!rows.partial);
});

test('a card that holds every word is not mixed with cards that hold some', () => {
  const rows = filterSources({ sources: PARTLY }, { query: 'agent memory benchmark' });
  assert.deepEqual(titles(rows), ['Raft']);
  assert.ok(!rows.partial);
});

test('the mark stays when the list is filtered and sorted', () => {
  const rows = filterSources({ sources: PARTLY }, { query: 'agent memory zebra', plugin: 'agentic-vault', kind: 'paper', sort: 'title' });
  assert.deepEqual([titles(rows), rows.partial], [['Agent memory survey'], true]);
});

// ---- order of the results

test('the exact title comes first, then titles, names, topics, summaries, purposes and quotations', () => {
  const sources = [
    card('Notes', { uses: quoted('the raft protocol') }),
    card('Timing', { uses: [use('agentic-vault', { purpose: 'raft timing' })] }),
    card('Consensus', { summary: 'About raft.' }),
    card('Elections', { tags: ['raft'] }),
    card('In search of an understandable algorithm', { aliases: ['Raft'] }),
    card('Understanding raft logs'),
    card('Raft'),
  ];
  const wanted = titles(sources).reverse();
  assert.deepEqual(search(sources, 'raft'), wanted);
  assert.deepEqual(search([...sources].reverse(), 'raft'), wanted, 'the order of the file has no say');
});

test('the exact title comes before a longer title that more repositories use', () => {
  const popular = card('Raft logs', { uses: [use('agentic-vault'), use('bqa')] });
  assert.deepEqual(search([popular, card('Raft')], 'raft'), ['Raft', 'Raft logs']);
});

test('the words as written come before the same meaning in other words, and whole words before parts', () => {
  assert.deepEqual(search([card('기억 연구'), card('Memory research')], 'memory'), ['Memory research', '기억 연구']);
  assert.deepEqual(search([card('Memorybank research'), card('Memory research')], 'memory'), ['Memory research', 'Memorybank research']);
});

test('the words side by side come before the same words apart', () => {
  const sources = [card('Memory of a language agent'), card('A new agent memory')];
  assert.deepEqual(search(sources, 'agent memory')[0], 'A new agent memory');
});

test('equal results are ordered by the number of repositories, then by title', () => {
  const sources = [card('Raft C'), card('Raft B'), card('Raft Z', { uses: [use('agentic-vault'), use('bqa')] })];
  assert.deepEqual(search(sources, 'raft'), ['Raft Z', 'Raft B', 'Raft C']);
});

test('the text beside a result shows the word in about ninety characters', () => {
  const words = 'filler words that say nothing of interest to anybody at all ';
  const hint = explainMatch(card('Plain', { uses: quoted(`${words.repeat(3)}the **quokka** paper ${words.repeat(3)}`) }), 'quokka');
  assert.equal(hint.field, '인용문');
  assert.match(hint.text, /^….* quokka .*…$/);
  assert.ok(hint.text.length <= 100, `${hint.text.length} characters`);
  assert.equal(explainMatch(card('Plain', { uses: quoted('the quokka paper') }), 'quokka').text, 'the quokka paper');
});

// ---- filters

const RAFT = card('Raft', { tags: ['합의'], uses: [use('agentic-vault', { status: 'applied' }), use('bqa', { status: 'compared' })] });
const PAXOS = card('Paxos', { tags: ['합의', '이론'], uses: [use('bqa', { status: 'applied' })] });
const ETCD = card('etcd', { kind: 'project', tags: ['합의'], uses: [use('agentic-vault', { status: 'tool' }), use('epcis', { status: 'tool' })] });
const RFC = card('RFC 9846', { kind: 'format', tags: ['통신'], uses: [use('epcis', { status: 'applied' }), use('bqa')] });
const MIXED = [RAFT, PAXOS, ETCD, RFC];

test('each filter works alone', () => {
  const wanted = [
    [{}, ['etcd', 'Paxos', 'Raft', 'RFC 9846']],
    [{ plugin: 'agentic-vault' }, ['etcd', 'Raft']],
    [{ plugin: 'decision-router' }, []],
    [{ plugin: 'shared' }, ['etcd', 'Raft', 'RFC 9846']],
    [{ compare: 'bqa' }, ['Paxos', 'Raft', 'RFC 9846']],
    [{ kind: 'project' }, ['etcd']],
    [{ kind: 'format' }, ['RFC 9846']],
    [{ status: 'applied' }, ['Paxos', 'Raft', 'RFC 9846']],
    [{ status: 'partial' }, []],
    [{ tag: '합의' }, ['etcd', 'Paxos', 'Raft']],
    [{ tag: '없는 주제' }, []],
    [{ query: 'raft' }, ['Raft']],
  ];
  for (const [options, names] of wanted) assert.deepEqual(pick(MIXED, options), names, JSON.stringify(options));
});

test('filters narrow each other', () => {
  const wanted = [
    [{ plugin: 'agentic-vault', compare: 'bqa' }, ['Raft']],
    [{ plugin: 'bqa', compare: 'agentic-vault' }, ['Raft']],
    [{ plugin: 'shared', kind: 'paper' }, ['Raft']],
    [{ plugin: 'shared', compare: 'epcis', tag: '합의' }, ['etcd']],
    [{ kind: 'paper', tag: '이론' }, ['Paxos']],
    [{ query: '합의', kind: 'paper', plugin: 'bqa', compare: 'agentic-vault', status: 'compared', tag: '합의' }, ['Raft']],
    [{ query: '합의', kind: 'format' }, []],
  ];
  for (const [options, names] of wanted) assert.deepEqual(pick(MIXED, options), names, JSON.stringify(options));
});

test('with one repository chosen, the status is the one of that repository', () => {
  assert.deepEqual(pick(MIXED, { plugin: 'bqa', status: 'applied' }), ['Paxos']);
  assert.deepEqual(pick(MIXED, { plugin: 'agentic-vault', status: 'applied' }), ['Raft']);
  assert.deepEqual(pick(MIXED, { plugin: 'shared', status: 'applied' }), ['Raft', 'RFC 9846']);
});

test('two uses by one repository do not make a card shared', () => {
  assert.deepEqual(pick([card('Raft', { uses: [use('bqa'), use('bqa')] })], { plugin: 'shared' }), []);
});

test('the numbers on the home page count each card once', () => {
  const sources = [...MIXED, card('Release notes', { kind: 'article' }), card('Raft logs', { uses: [use('bqa'), use('bqa')] })];
  assert.deepEqual(catalogStats({ sources }), { total: 6, papers: 3, projects: 2, articles: 1, shared: 3 });
  assert.deepEqual(catalogStats({ sources }, 'epcis'), { total: 2, papers: 0, projects: 2, articles: 0, shared: 2 });
  assert.deepEqual(catalogKindCounts({ sources }), { papers: 3, openSource: 1, formats: 1, articles: 1 });
  assert.deepEqual(catalogKindCounts({ sources }, 'epcis'), { papers: 0, openSource: 1, formats: 1, articles: 0 });
});

test('the names a topic and a repository had before still select the same cards', () => {
  const small = { sources: MIXED, tagAliases: { Consensus: '합의' } };
  assert.equal(canonicalTag(small, 'Consensus'), '합의');
  assert.equal(canonicalTag(small, '통신'), '통신');
  assert.deepEqual(titles(filterSources(small, { tag: 'Consensus' })), pick(MIXED, { tag: '합의' }));
  for (const plugin of ['pg-traceability', 'epcis-cbv']) {
    assert.deepEqual(pick(MIXED, { plugin }), ['etcd', 'RFC 9846'], plugin);
    assert.deepEqual(pick(MIXED, { plugin: 'bqa', compare: plugin }), ['RFC 9846'], plugin);
  }
  assert.deepEqual(pick(MIXED, { plugin: 'mes-barcode-bqa' }), pick(MIXED, { plugin: 'bqa' }));
});

test('Semantic Checker accepts both repository names and keeps existing filter links', () => {
  const id = 'semantic-crosscheck';
  const example = [card('Metric example', { uses: [use(id)] }), ...MIXED];
  assert.equal(repositoryURL(id), 'https://github.com/Technoetic/semantic-checker');
  for (const name of [id, 'semantic-checker', 'Semantic Crosscheck', 'Semantic Checker']) {
    assert.equal(canonicalPlugin(name), id);
    assert.deepEqual(pick(example, { plugin: name }), ['Metric example'], name);
    assert.deepEqual(search(example, name), ['Metric example'], name);
  }
  for (const slug of [id, 'semantic-checker']) {
    assert.deepEqual(search(example, 'https://github.com/Technoetic/' + slug), ['Metric example'], slug);
  }
});

test('CLI Kit accepts both repository names and keeps existing filter links', () => {
  const id = 'agent-cli-kit';
  const example = [card('CLI example', { uses: [use(id)] }), ...MIXED];
  assert.equal(repositoryURL(id), 'https://github.com/Technoetic/cli-kit');
  for (const name of [id, 'cli-kit', 'Agent CLI Kit', 'CLI Kit']) {
    assert.equal(canonicalPlugin(name), id);
    assert.deepEqual(pick(example, { plugin: name }), ['CLI example'], name);
    assert.deepEqual(search(example, name), ['CLI example'], name);
  }
  for (const slug of [id, 'cli-kit']) {
    assert.deepEqual(search(example, 'https://github.com/Technoetic/' + slug), ['CLI example'], slug);
  }
});

test('a repository in the search box selects what it cites, with its own card first', () => {
  const own = card('Technoetic/agentic-vault', { keys: ['github:technoetic/agentic-vault'], uses: [use('bqa')] });
  const names = ['agentic-vault', 'Agentic Vault', 'https://github.com/Technoetic/agentic-vault', 'technoetic/agentic-vault', 'https://github.com/Technoetic/agentic-vault/blob/main/README.md'];
  for (const query of names) assert.deepEqual(search([...MIXED, own], query), ['Technoetic/agentic-vault', 'etcd', 'Raft'], query);
  for (const query of ['pg-traceability', 'https://github.com/Technoetic/pg-traceability']) assert.deepEqual(search(MIXED, query), ['etcd', 'RFC 9846'], query);
});

test('cards called like the repository come before the others it cites, whatever name was typed', () => {
  const by = (title, more) => card(title, { uses: [use('epcis')], ...more });
  const guide = by('Guide to EPCIS and CBV');
  const sources = [by('Alpha', { uses: [use('epcis', { purpose: 'EPCIS 비교' })] }), by('zeta/tool', { summary: 'EPCIS 사건 검증기' }), by('Nu', { aliases: ['EPCIS core'] }), guide, card('EPCIS elsewhere')];
  assert.deepEqual(search(sources, 'EPCIS'), ['Guide to EPCIS and CBV', 'Nu', 'zeta/tool', 'Alpha']);
  for (const query of ['EPCIS & CBV', 'epcis-cbv', 'https://github.com/Technoetic/epcis-cbv']) {
    assert.deepEqual(search(sources, query), ['Guide to EPCIS and CBV', 'Nu', 'zeta/tool', 'Alpha'], query);
  }
  const said = options => filterSources({ sources }, { query: 'EPCIS', ...options }).citing;
  assert.deepEqual(said(), { id: 'epcis', own: false, named: true });
  assert.equal(said({ sort: 'title' }).named, false, 'another order puts nothing first');
  assert.equal(filterSources({ sources }, { query: 'Alpha' }).citing, undefined);
});

test('a release link shows the cards that came with that release, and an unknown one shows none', () => {
  const [first, second] = releases.filter(row => row.added.length);
  const sources = [card('Newest', { id: first.added[0] }), card('Before', { id: second.added[0] }), card('Without a date')];
  assert.deepEqual(pick(sources, { release: releaseId(first) }), ['Newest']);
  assert.deepEqual(pick(sources, { release: releaseId(second) }), ['Before']);
  assert.deepEqual(pick(sources, { release: 'recent' }), ['Before', 'Newest']);
  assert.deepEqual(pick(sources, { release: '2020-01-01-1-v0.0.1' }), []);
  assert.equal(pick(sources, { release: '' }).length, 3);
  assert.deepEqual(pick(sources, { sort: 'recent' }), ['Newest', 'Before', 'Without a date']);
});

// ---- order chosen by the reader

const lines = count => Array.from({ length: count }, () => line('a line'));
const DATED = [
  card('나중', { year: 2025, uses: [use('bqa', { evidence: lines(1) })] }),
  card('Beta', { year: null, uses: [use('bqa', { evidence: lines(4) }), use('epcis')] }),
  card('alpha', { year: 2023, uses: [use('bqa', { evidence: lines(2) }), use('epcis', { evidence: lines(3) })] }),
  card('가장 먼저', { year: 2025, uses: [use('bqa')] }),
  card('Gamma', { year: null, uses: [use('bqa', { evidence: lines(1) })] }),
];
const ORDERS = {
  'title': ['가장 먼저', '나중', 'alpha', 'Beta', 'Gamma'],
  'year-desc': ['가장 먼저', '나중', 'alpha', 'Beta', 'Gamma'],
  'year-asc': ['alpha', '가장 먼저', '나중', 'Beta', 'Gamma'],
  'connections': ['alpha', 'Beta', '가장 먼저', '나중', 'Gamma'],
  'citations': ['alpha', 'Beta', '나중', 'Gamma', '가장 먼저'],
  'recent': ['가장 먼저', '나중', 'alpha', 'Beta', 'Gamma'],
};

test('every order puts ties by title and cards without a year last', () => {
  for (const [sort, names] of Object.entries(ORDERS)) {
    assert.deepEqual(pick(DATED, { sort }), names, sort);
    assert.deepEqual(pick([...DATED].reverse(), { sort }), names, `${sort}, file reversed`);
  }
});

test('a chosen order replaces the order by fit, and an unknown order changes nothing', () => {
  const sources = [card('Raft', { year: 2014 }), card('About raft', { year: 2020 })];
  assert.deepEqual(search(sources, 'raft'), ['Raft', 'About raft']);
  for (const sort of ['', 'relevance', 'nonsense']) assert.deepEqual(pick(sources, { query: 'raft', sort }), ['Raft', 'About raft'], sort);
  assert.deepEqual(pick(sources, { query: 'raft', sort: 'year-desc' }), ['About raft', 'Raft']);
});

test('the number of quotations is enough to sort by when the quotations are not loaded yet', () => {
  const light = DATED.map(source => ({ ...source, uses: source.uses.map(({ evidence, ...rest }) => ({ ...rest, count: evidence.length })) }));
  for (const [sort, names] of Object.entries(ORDERS)) assert.deepEqual(pick(light, { sort }), names, sort);
  assert.deepEqual(pick(light, { query: 'alpha' }), ['alpha']);
  assert.equal(explainMatch(light[0], 'zebra'), null);
});

test('searching, filtering and sorting leave the catalogue as it was', () => {
  const order = [RFC, RAFT, ETCD, PAXOS];
  const small = { sources: [...order], tagAliases: {} };
  const before = structuredClone(small);
  for (const sort of ['', ...Object.keys(ORDERS)]) for (const query of ['', 'raft', 'agentic-vault', 'raft zebra']) filterSources(small, { query, sort });
  assert.deepEqual(small, before);
  assert.ok(small.sources.every((source, at) => source === order[at]));
});

test('a catalogue without cards gives an empty list', () => {
  for (const empty of [{}, { sources: [] }]) {
    for (const options of [{}, { query: 'raft' }, { query: 'agentic-vault' }, { query: 'arXiv:2502.12110' }, { sort: 'year-desc' }]) {
      assert.deepEqual([...filterSources(empty, options)], [], JSON.stringify(options));
    }
  }
});

// ---- pages

test('pages follow each other without a gap and stay within bounds', () => {
  const rows = Array.from({ length: 2 * PAGE_SIZE + 1 }, (_, at) => at);
  const pages = [1, 2, 3].map(number => sourcePage(rows, number));
  assert.deepEqual(pages.flatMap(page => page.rows), rows);
  assert.deepEqual(pages.map(({ page, pages: of, start }) => [page, of, start]), [[1, 3, 0], [2, 3, PAGE_SIZE], [3, 3, 2 * PAGE_SIZE]]);
  assert.equal(sourcePage(rows, '2').page, 2, 'the page number of an address is text');
  for (const asked of [99, '99']) assert.deepEqual([sourcePage(rows, asked).page, sourcePage(rows, asked).rows], [3, [2 * PAGE_SIZE]]);
  for (const asked of [0, -3, '-3', 1.5, 'two', '', null, undefined, NaN, Infinity]) assert.equal(sourcePage(rows, asked).page, 1, String(asked));
  assert.deepEqual(sourcePage([], 4), { page: 1, pages: 1, start: 0, rows: [] });
  assert.equal(sourcePage(rows.slice(0, PAGE_SIZE), 1).pages, 1, 'a full page is not followed by an empty one');
  assert.equal(sourcePage(rows, 1, LIST_SIZE).rows.length, Math.min(rows.length, LIST_SIZE));
});

// ---- the real catalogue

// One question to the whole catalogue takes about 30 ms, so these ask a part of the cards.
const every = step => catalog.sources.filter((_source, at) => at % step === 0);

test('the title of a card, typed into the search box, shows that card first', () => {
  const titleKeys = catalog.sources.map(source => nameKey(source.title));
  const names = catalog.sources.map(source => [source.title, ...source.aliases].map(text => ` ${nameKey(text)} `).join('\n'));
  const insideAnother = catalog.sources.filter((_source, at) => names.some((text, other) => other !== at && text.includes(` ${titleKeys[at]} `)));
  assert.ok(insideAnother.length, 'no title is part of another one');
  const late = [...new Set([...insideAnother, ...every(10)])].filter(source => {
    const [first] = filterSources(catalog, { query: source.title });
    return nameKey(first?.title ?? '') !== nameKey(source.title);
  });
  assert.deepEqual(titles(late), []);
});

test('a whole citation shows the cited paper, not every card with some of its words', () => {
  const papers = catalog.sources.filter(source => source.kind === 'paper' && source.firstAuthor && source.year);
  for (const source of papers.filter((_source, at) => at % 40 === 0)) {
    const rows = filterSources(catalog, { query: `${source.firstAuthor} et al. (${source.year}). "${source.title}"` });
    assert.ok(rows.includes(source) && !rows.partial, source.title);
  }
});

test('the first words of a summary, a purpose or a quotation find the card they stand in', () => {
  const start = text => plainExcerpt(text).split(/\s+/).slice(0, 4).join(' ');
  for (const source of every(50)) {
    const [{ purpose, evidence }] = source.uses;
    for (const query of [source.summary, purpose, evidence[0].excerpt].map(start)) {
      assert.ok(filterSources(catalog, { query }).includes(source), `${source.title}: ${query}`);
    }
  }
});

test('the filters of the list divide the cards without losing one', () => {
  const all = filterSources(catalog);
  const byKind = Object.keys(KINDS).map(kind => filterSources(catalog, { kind }));
  assert.ok(byKind.every(rows => rows.length), 'a kind without cards');
  assert.equal(byKind.flat().length, all.length);
  assert.equal(new Set(byKind.flat()).size, catalog.sources.length);
  const byRepository = Object.keys(catalog.snapshots).flatMap(plugin => filterSources(catalog, { plugin }));
  assert.equal(new Set(byRepository).size, catalog.sources.length);
});

test('the numbers on the home page are those that the filters of the list give', () => {
  for (const plugin of ['all', ...Object.keys(catalog.snapshots)]) {
    const listed = kind => filterSources(catalog, { plugin, kind }).length;
    const { total, papers, projects, articles } = catalogStats(catalog, plugin);
    const split = catalogKindCounts(catalog, plugin);
    assert.deepEqual([papers, projects, articles], [listed('paper'), listed('project') + listed('format'), listed('article')], plugin);
    assert.deepEqual([papers + projects + articles, listed('all')], [total, total], plugin);
    assert.deepEqual(split, { papers: listed('paper'), openSource: listed('project'), formats: listed('format'), articles: listed('article') }, plugin);
    assert.equal(split.openSource + split.formats, projects, plugin);
    assert.equal(split.papers + split.openSource + split.formats + split.articles, total, plugin);
  }
  assert.equal(catalogStats(catalog).shared, filterSources(catalog, { plugin: 'shared' }).length);
});

test('every topic has cards, and every old topic name leads to one', () => {
  for (const { name } of catalog.topics) assert.ok(filterSources(catalog, { tag: name }).length, name);
  for (const [name, now] of Object.entries(catalog.tagAliases)) {
    assert.ok(catalog.topics.some(topic => topic.name === now), `${name} -> ${now}`);
    assert.deepEqual(filterSources(catalog, { tag: name }), filterSources(catalog, { tag: now }), name);
  }
});

test('questions a reader would type find cards about them', () => {
  const about = {
    '에이전트 기억': /memory|기억/i,
    'prompt injection': /injection|인젝션|주입/i,
    '프롬프트 인젝션을 막는 방법': /injection|인젝션|주입/i,
    '행 수준 보안': /row|RLS|행 수준/i,
    'mlkem': /ML-?KEM/i,
    '바코드 인쇄 품질': /15415|15416|print|인쇄/i,
  };
  for (const [query, wanted] of Object.entries(about)) {
    const rows = filterSources(catalog, { query });
    assert.ok(rows.length && !rows.partial, `${query}: ${rows.length} cards`);
    const [{ title, summary, tags }] = rows;
    assert.match([title, summary, ...tags].join(' '), wanted, `${query}: ${title}`);
  }
});

// The questions were written from the cards before any of them was asked.
test('of 430 questions a reader would type none finds nothing, and nearly all show a right card among the first ten', async () => {
  const questions = JSON.parse(await readFile(new URL('fixtures/search-questions.json', import.meta.url), 'utf8'));
  const ids = new Set(catalog.sources.map(source => source.id));
  assert.deepEqual(questions.flatMap(({ cards }) => cards.filter(id => !ids.has(id))), [], 'cards that are gone');
  const answers = questions.map(({ ask, cards }) => ({ ask, cards, rows: filterSources(catalog, { query: ask }) }));
  assert.deepEqual(answers.filter(({ rows }) => !rows.length).map(({ ask }) => ask), [], 'questions without an answer');
  const missed = answers.filter(({ cards, rows }) => !rows.slice(0, 10).some(({ id }) => cards.includes(id)));
  assert.ok(missed.length <= 22, `${missed.length} missed: ${missed.map(({ ask }) => ask).join(', ')}`);
});

test('every old topic name, typed into the search box, finds a card', () => {
  assert.deepEqual(Object.keys(catalog.tagAliases).filter(query => !filterSources(catalog, { query }).length), []);
});

test('a loan word shows its card first, not cards that hold the parts of the word', () => {
  const first = { '시맨틱 레이어': /semantic layer|의미 계층/i, '시맨틱': /semantic/i, '데이터매트릭스': /data ?matrix/i, '데이터 매트릭스': /data ?matrix/i, 'Data Matrix': /data ?matrix/i };
  for (const [query, wanted] of Object.entries(first)) {
    const rows = filterSources(catalog, { query });
    assert.ok(rows.length && !rows.partial, `${query}: ${rows.length} cards`);
    assert.match([rows[0].title, rows[0].summary, ...rows[0].tags].join(' '), wanted, query);
  }
});
