import test from 'node:test';
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {createHash} from 'node:crypto';
import {sourceArtwork,artworkCover} from '../src/screens/art.mjs';
import {artworkIndex} from '../src/screens/artwork-index.mjs';

const pendingArtwork=new Set([
  // Prompt Router v0.2.1: newly identified sources use the text cover until commissioned.
  'url:https://bizrouter.ai/docs/embeddings',
  'url:https://bizrouter.ai/docs/systemone',
  'url:https://learn.chatgpt.com/docs/hooks',
  'url:https://docs.typesafe.ai/models',
  'github:technoetic/agentic-vault',
  // v0.45.0 disagreement-triage sources: text fallback until their commission artwork lands.
  'arxiv:2110.09316',
  'arxiv:1309.7129',
  // v0.46.0 Survey of Surveys DR3: text fallback until its commission artwork lands.
  'arxiv:2611.07936',
  // v0.14.0 node-pg-defense RFC: text fallback until its commission artwork lands.
  'url:https://www.rfc-editor.org/rfc/rfc9579',
  'url:https://datatracker.ietf.org/doc/rfc9881',
  'url:https://www.rfc-editor.org/rfc/rfc9266.html',
  'url:https://www.rfc-editor.org/rfc/rfc8446',
  // v0.15.1 node-pg-defense control 49 sources: text fallback until their commission artwork lands.
  'url:https://www.rfc-editor.org/rfc/rfc10024.html',
  'url:https://www.postgresql.org/docs/18/runtime-config-connection.html',
  'url:https://nodejs.org/api/tls.html',
  'url:https://www.postgresql.org/docs/current/monitoring-stats.html',
  'url:https://nodejs.org/api/webcrypto.html',
  'url:https://csrc.nist.gov/pubs/sp/800/38/d/final',
  'url:https://docs.oasis-open.org/kmip/kmip-profiles/v3.0/kmip-profiles-v3.0.pdf',
  'url:https://cyclonedx.org/docs/1.6/json',
  'url:https://www.ncsc.go.kr/',
  'url:https://www.kpqc.or.kr/',
  'url:https://www.rfc-editor.org/rfc/rfc9802.html',
  'url:https://csrc.nist.gov/pubs/sp/800/208/final',
  'url:https://googlechrome.github.io/chromerootprogram/cqrp/policy',
  // v0.16.0/v0.17.0 node-pg-defense sources: text fallback until their commission artwork lands.
  'url:https://nodejs.org/en/blog/vulnerability/december-2026-security-releases',
  'url:https://eprint.iacr.org/2023/1933',
  'url:https://eprint.iacr.org/2020/1525',
  'url:https://www.rfc-editor.org/info/rfc10082',
  'url:https://eprint.iacr.org/2026/2414',
  'url:https://www.rfc-editor.org/info/rfc9846',
  'url:https://www.rfc-editor.org/info/rfc9909',
  'url:https://www.rfc-editor.org/info/rfc9814',
  'url:https://www.rfc-editor.org/info/rfc9882',
  'url:https://www.nsa.gov/Cybersecurity/Quantum',
  'url:https://www.rfc-editor.org/info/rfc10073',
  'url:https://www.rfc-editor.org/info/rfc10042',
  // v0.48.0/v0.49.0 semantic-crosscheck sources: text fallback until their commission artwork lands.
  'arxiv:1806.04649',
  'arxiv:1910.07820',
  'arxiv:2610.03447',
  'arxiv:2602.19363',
  'arxiv:2412.10544',
  'github:ontop/ontop',
  'github:rdflib/pyshacl',
  'github:liveontologies/elk-reasoner',
  'doi:10.4018/ijswis.2014040102',
  'github:sdm-tib/trav-shacl',
  'github:rdf-ext/shacl-engine',
  // v0.3.0 / v0.4.0 agentic-vault-decision-router sources: text fallback until their commission artwork lands.
  'arxiv:2605.18796',
  'arxiv:2609.11446',
  'arxiv:2610.07354',
  'arxiv:2410.10347',
  'arxiv:2505.19970',
  'doi:10.1145/1571941.1572114',
  'arxiv:2402.12997',
  'arxiv:2505.06416',
  'arxiv:2612.00868',
  'arxiv:2505.03275',
  'arxiv:2503.01763',
  'arxiv:2506.01056',
  'arxiv:2502.03771',
  'arxiv:2611.02498',
  'arxiv:2606.13949',
  'arxiv:2610.16778',
  'arxiv:2406.18665',
  'arxiv:2403.12031',
  'github:vllm-project/semantic-router',
  'github:ulab-uiuc/llmrouter',
  'github:aurelio-labs/semantic-router',
  'github:lm-sys/routellm',
  'github:withmartian/routerbench',
  'github:langchain-ai/langgraph-bigtool',
]);

const catalog=JSON.parse(await readFile(new URL('../data/catalog.json',import.meta.url),'utf8'));
const manifest=JSON.parse(await readFile(new URL('../docs/card-artwork-unique-prompts.json',import.meta.url),'utf8'));
const registry=JSON.parse(await readFile(new URL('../data/registry.source.json',import.meta.url),'utf8'));
const excludedIds=new Set(JSON.parse(await readFile(new URL('../data/excluded-sources.json',import.meta.url),'utf8')).sources.map(entry=>entry.id));
// Name-only mentions and dead-link exclusions keep their audit records and artwork history but are not published.
const unpublishedSources=new Map(registry.sources.filter(source=>source.kind==='research-name'||excludedIds.has(source.id)).map(source=>[source.id,source]));
const assertExcluded=id=>assert.ok(!catalog.sources.some(source=>source.id===id),`Excluded source is still published: ${id}`);
const completedArtwork=[
  ['url:https://code.claude.com/docs/en/skills',138],
  ['url:https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-fable-5-2',139],
  ['url:https://www.unicode.org/versions/Unicode18.0.0/core-spec/chapter-3',140],
  ['url:https://www.unicode.org/reports/tr15/tr15-58.html',141],
  ['url:https://yaml.org/spec/1.2.2',142],
  ['arxiv:2611.09807',143],
  ['arxiv:2611.09662',144],
  ['arxiv:2611.09721',145],
  ['arxiv:2502.05167',146],
  ['arxiv:2404.06654',147],
  ['arxiv:2411.06037',148],
  ['github:nvidia/ruler',149]
];
const avCatalogVersion=catalog.snapshots['agentic-vault'].version;
// The four v0.50.0 references now have separately commissioned artwork as well.
const completedAv050Artwork=[
  ['url:https://www.youtube.com/watch?v=iysCcCRKZA4',169,'agent-scale-git-video'],
  ['url:https://github.blog/engineering/infrastructure/inside-githubs-new-git-storage-architecture',170,'github-rubicon'],
  ['url:https://www.anthropic.com/research/redesigning-source-control',171,'anthropic-scion'],
  ['url:https://openai.com/index/scaling-git-at-openai',172,'openai-pando']
];
const completedReleaseArtwork=[
  ['url:https://antigravity.google/docs/cli/commands/permissions',154],
  ['url:https://antigravity.google/docs/build-plugins',155],
  ['url:https://antigravity.google/docs/cli/reference',156],
  ['url:https://antigravity.google/docs/customization-discovery',157],
  ['url:https://antigravity.google/docs/faq',158],
  ['url:https://antigravity.google/docs/hooks',159],
  ['url:https://antigravity.google/docs/permissions',160],
  ['url:https://antigravity.google/docs/plugins',161],
  ['url:https://antigravity.google/docs/rules',162],
  ['url:https://antigravity.google/docs/settings',163],
  ['url:https://antigravity.google/docs/skills',164],
  ['github:google-antigravity/antigravity-cli',165],
  ['github:obra/superpowers',166],
  ['github:q00/ouroboros',167],
  ['github:tw93/waza',168]
];
const pinnedFile=url=>url.replace(new RegExp('/blob/[0-9a-f]{40}/'),'/blob/<commit>/').replace(new RegExp('#L[0-9]+$'),'');
const releasedFile=url=>pinnedFile(url).replace('/blob/<commit>/docs/releases/v0.52.0.md','/blob/<commit>/docs/releases/v0.52.1.md');
const completedLatestArtwork=[
  ['url:https://artificialanalysis.ai/evaluations/decision-index',173,'decision-index'],
  ['url:https://bizrouter.ai/docs/decisions',174,'bizrouter-decisions'],
  ['url:https://diataxis.fr/',175,'diataxis'],
  ['url:https://peps.python.org/pep-0664',176,'python-lifecycle'],
  ['url:https://www.postgresql.org/support/versioning',177,'postgresql-support'],
  ['url:https://adoptium.net/support',178,'temurin-support'],
  ['url:https://www.postgresql.org/list/pgsql-hackers/since/202607270000',179,'dst-order'],
  ['github:nodejs/release',180,'node-release']
];
// The ten remaining sources now have independently generated, source-specific artwork.
const completedCurrentArtwork=[
  ['url:https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets',181,'rulesets','article','SCOPED RULE ARCHITECTURE'],
  ['url:https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets',182,'rule-options','article','CONFIGURABLE RULE MECHANISMS'],
  ['url:https://docs.github.com/en/code-security/how-tos/report-and-fix-vulnerabilities/configure-vulnerability-reporting/configure-for-a-repository',183,'private-reporting','article','PRIVATE DISCLOSURE CHANNEL'],
  ['url:https://docs.jj-vcs.dev/latest/guides/divergence',184,'divergent-changes','article','COEXISTING DIVERGENT CHANGES'],
  ['url:https://slsa.dev/spec/v1.2/source-requirements',185,'slsa-source','article','SOURCE PROVENANCE REQUIREMENTS'],
  ['arxiv:2407.02348',186,'agreement-cascade','paper','AGREEMENT-GATED CASCADE'],
  ['arxiv:2403.14720',187,'spotlighting','paper','MARKED UNTRUSTED INPUT'],
  ['doi:10.1145/3654991',188,'query-plans','paper','DIFFERENTIAL QUERY ROUTES'],
  ['arxiv:2607.10139',189,'model-jury','paper','CROSS-MODEL JURY'],
  ['arxiv:2510.09023',190,'adaptive-attacks','paper','ADAPTIVE BOUNDARY PROBE']
];

test('all twelve formerly unillustrated references render their own exact card and detail images',()=>{
  for(const [id,index] of completedArtwork){
    const source=catalog.sources.find(source=>source.id===id);
    assert.ok(source,`Missing catalog source: ${id}`);
    const output=`media/cards/card-${index}${index===149?'-v2':''}.webp`;
    const expected=new URL(`../${output}`,import.meta.url).href;
    assert.equal(sourceArtwork(source).src,expected,`Missing dedicated artwork: ${id}`);
    const record=manifest.assets.find(asset=>asset.sourceId===id);
    assert.equal(record.index,index);
    assert.equal(record.output,output);
    if(index===149) assert.ok(record.refinementPrompts?.length,'The refined RULER artwork retains its exact edit prompt');
    assert.deepEqual(record.dimensions,[960,640]);
    const citations=source.uses.flatMap(use=>use.evidence.map(row=>row.url));
    assert.deepEqual(record.evidenceUrls,citations);
    assert.deepEqual(record.currentEvidenceUrls,citations);
    if(avCatalogVersion==='v0.47.0') assert.deepEqual(record.generationEvidenceUrls,citations);
    else assert.deepEqual(record.generationEvidenceUrls.map(pinnedFile),citations.map(pinnedFile));
    for(const detail of [false,true]){
      const html=artworkCover(source,{detail});
      assert.ok(html.includes(detail?'detail-art':'source-art'));
      assert.ok(!html.includes('is-art-fallback'));
      assert.ok(html.includes('<img data-source-artwork'));
      assert.ok(html.includes(`src="${expected}"`));
    }
  }
});
const newlyCommissioned=new Set([
  'url:https://www.usenix.org/conference/osdi14/technical-sessions/presentation/pillai',
  'github:madthanu/alice','github:treeverse/dvc','arxiv:2407.12784','github:ai-secure/agentpoison'
]);
const sxc021Commissioned=new Set([
  'github:datacontract/datacontract-cli',
  'github:bitol-io/open-data-contract-standard',
  'github:pganalyze/libpg_query',
  'github:lelit/pglast',
  'arxiv:2504.12058',
  'github:pierresenellart/provenance-lean'
]);
const newReleaseCommissioned=new Set([
  "url:https://code.claude.com/docs/en/hooks",
  "url:https://code.claude.com/docs/en/plugins/cli-reference",
  "url:https://code.claude.com/docs/en/worktrees",
  "url:https://factory.com/news/evaluating-compression",
  "arxiv:2610.31778",
  "arxiv:2607.20972",
  "arxiv:2607.19865",
  "arxiv:2606.22528",
  "url:https://papers.voltropy.com/LCM",
  "arxiv:2610.30571",
  "github:gastownhall/beads",
  "github:phenomnomnominal/betterer",
  "github:logpai/drain3",
  "github:joeblackwaslike/lessons-learned",
  "github:martian-engineering/lossless-claw",
  "github:manuelschipper/nah",
  "github:prometheus/prometheus",
  "url:https://manpages.debian.org/unstable/reprotest/reprotest.1.en.html",
  "github:sourcegraph/sourcegraph-public-snapshot",
  "github:wenjing95/stale-docs-data",
  "github:python-trio/trio",
  "github:sourcegraph/zoekt"
]);

test('artwork provenance assigns each generated file and exact prompt to its source',async()=>{
  assert.equal(manifest.count,manifest.assets.length);
  assert.equal(new Set(manifest.assets.map(asset=>asset.sourceId)).size,manifest.assets.length);
  assert.equal(new Set(manifest.assets.map(asset=>asset.output)).size,manifest.assets.length);
  assert.equal(new Set(manifest.assets.map(asset=>asset.label)).size,manifest.assets.length);
  assert.equal(new Set(manifest.assets.map(asset=>asset.prompt)).size,manifest.assets.length);
  assert.equal(new Set(manifest.assets.map(asset=>asset.factualConcept)).size,manifest.assets.length);
  const hashes=[];
  for(const asset of manifest.assets){
    const source=catalog.sources.find(source=>source.id===asset.sourceId) ?? unpublishedSources.get(asset.sourceId);
    assert.ok(source,`Unknown artwork source: ${asset.sourceId}`);
    const expected=new URL(`../${asset.output}`,import.meta.url);
    assert.equal(artworkIndex[asset.sourceId].src,expected.href);
    const bytes=await readFile(expected),digest=createHash('sha256').update(bytes).digest('hex');
    assert.equal(digest,asset.sha256);
    assert.equal(bytes.length,asset.bytes);
    assert.ok(asset.prompt.trim());
    hashes.push(digest);
    assert.ok(asset.generationEvidenceUrls.length);
    assert.deepEqual(asset.currentEvidenceUrls,asset.evidenceUrls);
    assert.deepEqual(asset.currentEvidenceUrls,source.uses.flatMap(use=>use.evidence.map(row=>row.url)));
  }
  assert.equal(new Set(hashes).size,manifest.assets.length);
});

test('the five Semantic Crosscheck v0.40.0 sources retain their original release evidence and identity', () => {
  const assigned = [
    ['github:reata/sqllineage', 'sqllineage', 'reference'],
    ['doi:10.1145/1989284.1989302', 'provenance', 'background', 'arxiv:1101.1110'],
    ['github:dbt-labs/metricflow', 'metricflow', 'reference'],
    ['doi:10.1109/ecbs.2007.47', 'ipog', 'background', 'url:https://www.nist.gov/publications/ipog-general-strategy-t-way-software-testing'],
    ['github:microsoft/pict', 'pict', 'reference'],
  ];
  const snapshot = catalog.snapshots['semantic-crosscheck'];
  const releaseFile = 'docs/releases/v0.40.0.md';
  const originals = new Set(manifest.assets.slice(0, 362).map(asset => asset.delivery?.sourceSha256));
  for (const [offset, [id, slug, role, alternateKey]] of assigned.entries()) {
    const source = catalog.sources.find(row => row.id === id);
    const card = manifest.assets.find(row => row.sourceId === id);
    assert.ok(source && card, id);
    if (alternateKey) assert.ok(source.keys.includes(alternateKey), alternateKey);
    assert.equal(card.output, `media/cards/card-${363 + offset}-${slug}.webp`);
    assert.deepEqual(card.generationReferenceUrls, [source.url]);
    assert.equal(card.generationEvidenceUrls.length, 1);
    assert.match(card.generationEvidenceUrls[0], /^https:\/\/github\.com\/Technoetic\/semantic-crosscheck\/blob\/[a-f0-9]{40}\/docs\/releases\/v0\.40\.0\.md#L[1-9]\d*$/);
    assert.match(card.delivery.sourceSha256, /^[a-f0-9]{64}$/);
    assert.ok(!originals.has(card.delivery.sourceSha256), id);
    originals.add(card.delivery.sourceSha256);
    if (snapshot.version === 'v0.40.0') {
      const use = source.uses.find(row => row.plugin === 'semantic-crosscheck');
      assert.equal(use.role, role);
      assert.equal(use.evidence.length, 1);
      const [evidence] = use.evidence;
      assert.equal(evidence.file, releaseFile);
      assert.ok(evidence.excerpt.includes(`(${source.url})`));
      assert.deepEqual(card.generationEvidenceUrls, [evidence.url]);
      assert.equal(evidence.url, `https://github.com/Technoetic/semantic-crosscheck/blob/${snapshot.commit}/${releaseFile}#L${evidence.line}`);
    }
  }
});

test('every current catalog source renders its dedicated image in the gallery and detail view',()=>{
  const publicArtwork=manifest.assets.filter(asset=>!unpublishedSources.has(asset.sourceId));
  // Published sources that render the text fallback: no commissioned image and no pending entry.
  const textFallback=catalog.sources.filter(source=>!publicArtwork.some(asset=>asset.sourceId===source.id)&&!pendingArtwork.has(source.id));
  // A source without commissioned artwork renders the text fallback; it needs no manifest entry.
  // Manifest entries name audit-only records too, so compare only what is published.
  const catalogIds=new Set(catalog.sources.map(source=>source.id));
  const rendered=new Set([...publicArtwork.map(asset=>asset.sourceId),...pendingArtwork].filter(id=>catalogIds.has(id)));
  // A dead-link exclusion is still recorded but permanently out of the public gallery.
  assert.deepEqual(rendered,new Set([...catalogIds].filter(id=>!excludedIds.has(id))));
  const images=[];
  for(const source of catalog.sources){
    const art=sourceArtwork(source);
    if(pendingArtwork.has(source.id)){
      assert.equal(art.src,null);
      for(const detail of [false,true]){
        const html=artworkCover(source,{detail});
        assert.ok(html.includes('is-art-fallback'));
        assert.ok(!html.includes('<img data-source-artwork'));
      }
      continue;
    }
    assert.ok(art.src,`Missing commissioned artwork: ${source.id}`);
    if(!excludedIds.has(source.id))images.push(art.src);
    for(const detail of [false,true]){
      const html=artworkCover(source,{detail});
      if(excludedIds.has(source.id))continue;
      assert.ok(!html.includes('is-art-fallback'),`Fallback rendered for ${source.id}`);
      assert.ok(html.includes('<img data-source-artwork'));
      assert.ok(html.includes(art.src));
    }
  }
  assert.equal(new Set(images).size,images.length,'Different cards must not share topic artwork');
  // Pending entries may name a source that is not published yet, so only direction one holds.
  for(const id of textFallback.map(source=>source.id)) assert.ok(pendingArtwork.has(id)||excludedIds.has(id),`Undeclared text fallback: ${id}`);
  // One commissioned/excluded row still reports its source as an image path (404-removed from the gallery),
  // so it is counted in images and not in the fallback total.
  // 406 published images + 7 pending text fallbacks = the 413 public rows (one dead link excluded).
  assert.equal(images.length + [...pendingArtwork].filter(id=>catalog.sources.some(source=>source.id===id)&&!excludedIds.has(id)).length,
    catalog.sources.filter(source=>!excludedIds.has(source.id)).length);
});

test('the four formerly uncommissioned v0.50.0 sources render their exact separate images',()=>{
  for(const [id,index,slug] of completedAv050Artwork){
    const source=catalog.sources.find(source=>source.id===id);
    assert.equal(source.kind,'article');
    const record=manifest.assets.find(asset=>asset.sourceId===id);
    assert.equal(record.index,index);
    assert.equal(record.output,`media/cards/card-${index}-${slug}.webp`);
    for(const detail of [false,true]){
      const html=artworkCover(source,{detail});
      assert.ok(!html.includes('is-art-fallback'));
      assert.ok(html.includes('<img data-source-artwork'));
      assert.ok(html.includes(sourceArtwork(source).src));
    }
  }
});

test('the fifteen formerly unillustrated v0.48 and v0.49 sources render their exact separately commissioned images',()=>{
  const records=manifest.assets.slice(153,168);
  assert.deepEqual(records.map(asset=>[asset.sourceId,asset.index]),completedReleaseArtwork);
  assert.equal(new Set(records.map(asset=>asset.prompt)).size,15);
  assert.equal(new Set(records.map(asset=>asset.factualConcept)).size,15);
  for(const [id,index] of completedReleaseArtwork){
    const source=catalog.sources.find(source=>source.id===id);
    assert.ok(source,`Missing catalog source: ${id}`);
    assert.equal(source.kind,id.startsWith('url:')?'article':'project');
    const record=manifest.assets.find(asset=>asset.sourceId===id);
    assert.ok(record,`Missing commissioned artwork: ${id}`);
    assert.equal(record.index,index);
    assert.match(record.output,new RegExp(`^media/cards/card-${index}-[a-z0-9-]+\\.webp$`));
    assert.deepEqual(record.dimensions,[960,640]);
    assert.ok(record.prompt.trim());
    assert.ok(record.factualConcept.trim());
    assert.ok(record.generationEvidenceUrls.length);
    const citations=source.uses.flatMap(use=>use.evidence.map(row=>row.url));
    assert.deepEqual(record.evidenceUrls,citations);
    assert.deepEqual(record.currentEvidenceUrls,citations);
    const expected=new URL(`../${record.output}`,import.meta.url).href;
    assert.equal(sourceArtwork(source).src,expected);
    for(const detail of [false,true]){
      const html=artworkCover(source,{detail});
      assert.ok(html.includes(detail?'detail-art':'source-art'));
      assert.ok(!html.includes('is-art-fallback'));
      assert.ok(html.includes('<img data-source-artwork'));
      assert.ok(html.includes(`src="${expected}"`));
    }
  }
});

test('the v0.24 catalog publishes four distinct source-specific raster assignments together',()=>{
  const ids=[
    'github:stryker-mutator/stryker-js',
    'github:stryker-mutator/mutation-testing-elements',
    'arxiv:2004.00481',
    'github:georgia-tech-db/spes'
  ];
  const published=['v0.24.0','v0.27.0','v0.28.0','v0.29.0','v0.30.0','v0.31.0','v0.31.1','v0.32.0','v0.33.0','v0.34.0','v0.35.0','v0.36.0','v0.37.0','v0.38.0','v0.39.0','v0.40.0','v0.41.0','v0.42.0','v0.43.0','v0.44.0','v0.45.0','v0.46.0','v0.47.0','v0.48.0','v0.49.0'].includes(catalog.snapshots['semantic-crosscheck'].version);
  for(const id of ids){
    const source=catalog.sources.find(source=>source.id===id);
    const record=manifest.assets.find(asset=>asset.sourceId===id);
    if(!published){
      assert.equal(source,undefined,'An unreleased snapshot must not invent a public source use');
      assert.equal(record,undefined,'Artwork assignment is pending the actual public source citation');
      continue;
    }
    assert.ok(source,`Missing v0.24 source ${id}`);
    assert.ok(record,`Missing separately commissioned image ${id}`);
    assert.match(record.output,/\.webp$/);
    assert.equal(sourceArtwork(source).src,new URL(`../${record.output}`,import.meta.url).href);
    assert.deepEqual(record.currentEvidenceUrls,source.uses.flatMap(use=>use.evidence.map(row=>row.url)));
    assert.ok(record.generationEvidenceUrls.length);
  }
});

test('the original 137 commissioned images retain their generation records and binary identities',()=>{
  const generationRecords=manifest.assets.slice(0,137).map(asset=>Object.fromEntries(
    Object.entries(asset).filter(([key])=>!['evidenceUrls','currentEvidenceUrls'].includes(key))
  ));
  const digest=createHash('sha256').update(JSON.stringify(generationRecords)).digest('hex');
  assert.equal(digest,'97ffb3dbe6005aa2d0c45c3e8e2741ae1b49217fafadbf7ff50044293455539b');
});

test('the twelve images commissioned at agentic-vault v0.47.0 keep their generation records when citations move',()=>{
  const generationRecords=manifest.assets.slice(137,149).map(asset=>Object.fromEntries(
    Object.entries(asset).filter(([key])=>!['evidenceUrls','currentEvidenceUrls'].includes(key))
  ));
  assert.deepEqual(generationRecords.map(record=>[record.sourceId,record.index]),completedArtwork);
  const digest=createHash('sha256').update(JSON.stringify(generationRecords)).digest('hex');
  assert.equal(digest,'28d76e85647acd97c35566b48bb66d664b3a38175314f73aa60cfb7537cc5da8');
});

test('all original 172 images retain their immutable records when the next eight are commissioned',()=>{
  const generationRecords=manifest.assets.slice(0,153).map(asset=>Object.fromEntries(
    Object.entries(asset).filter(([key])=>!['evidenceUrls','currentEvidenceUrls'].includes(key))
  ));
  assert.equal(generationRecords.length,153);
  const digest=createHash('sha256').update(JSON.stringify(generationRecords)).digest('hex');
  assert.equal(digest,'290310e9b78b760862ac224e5a3b01b26eb505dcb75f35a93b32119db335f71c');
  const originalRecords=manifest.assets.slice(0,172);
  assert.equal(originalRecords.length,172);
  // The full records hold the current evidence URLs, which follow the agentic-vault rows when a release repins them.
  if(avCatalogVersion==='v0.51.0') assert.equal(createHash('sha256').update(JSON.stringify(originalRecords)).digest('hex'),'cd4937c7f636bd80c50a2a4ebe7f553884fc0aabff586fee82ac51bd0465df1b');
  const immutableRecords=originalRecords.map(asset=>Object.fromEntries(
    Object.entries(asset).filter(([key])=>!['evidenceUrls','currentEvidenceUrls'].includes(key))
  ));
  assert.equal(createHash('sha256').update(JSON.stringify(immutableRecords)).digest('hex'),'8cfd6cc21d1b8233cec30417cd5a43fe92646d793ec0ba19ddf4dcdd389285d4');
});

test('each v0.21.1 reference renders its own exact commissioned card and detail image',()=>{
  const expectedCards=[
    ['github:datacontract/datacontract-cli','132'],
    ['github:bitol-io/open-data-contract-standard','133'],
    ['github:pganalyze/libpg_query','134'],
    ['github:lelit/pglast','135'],
    ['arxiv:2504.12058','136'],
    ['github:pierresenellart/provenance-lean','137']
  ];
  assert.equal(sxc021Commissioned.size,6);
  for(const [id,index] of expectedCards){
    assert.ok(sxc021Commissioned.has(id));
    const source=catalog.sources.find(source=>source.id===id);
    assert.ok(source);
    const expected=new URL(`../media/cards/card-${index}.webp`,import.meta.url).href;
    assert.equal(sourceArtwork({id}).src,expected);
    const record=manifest.assets.find(asset=>asset.sourceId===id);
    assert.equal(record.output,`media/cards/card-${index}.webp`);
    assert.deepEqual(record.dimensions,[960,640]);
    const citations=source.uses.flatMap(use=>use.evidence.map(row=>row.url));
    assert.deepEqual(record.evidenceUrls,citations);
    assert.deepEqual(record.currentEvidenceUrls,citations);
    // The original 137-record hash above protects these exact generation URLs.
    // Current evidence can be repinned without rewriting how an image was made.
    assert.ok(record.generationEvidenceUrls.length);
    for(const detail of [false,true]){
      const html=artworkCover({id,title:'Commissioned <reference>'},{detail});
      assert.ok(html.includes(detail?'detail-art':'source-art'));
      assert.ok(!html.includes('is-art-fallback'));
      assert.ok(html.includes('<img data-source-artwork'));
      assert.ok(html.includes(`src="${expected}"`));
    }
  }
});

test('dedicated card images have different actual file contents',async()=>{
  const illustrated=catalog.sources.filter(source=>sourceArtwork(source).src);
  const hashes=await Promise.all(illustrated.map(async source=>{
    const bytes=await readFile(new URL(sourceArtwork(source).src));
    assert.equal(bytes.subarray(0,4).toString(),'RIFF');
    assert.equal(bytes.subarray(8,12).toString(),'WEBP');
    return createHash('sha256').update(bytes).digest('hex');
  }));
  assert.equal(new Set(hashes).size,illustrated.length,'A renamed copy of another image is still shared artwork');
});

test('the five newly commissioned references render their own card and detail images',()=>{
  const urls=new Set();
  for(const id of newlyCommissioned){
    const art=sourceArtwork({id});
    assert.ok(art.src);
    urls.add(art.src);
    for(const detail of [false,true]){
      const html=artworkCover({id,title:'Commissioned <reference>'},{detail});
      assert.ok(html.includes(detail?'detail-art':'source-art'));
      assert.ok(!html.includes('is-art-fallback'));
      assert.ok(html.includes('<img data-source-artwork'));
      assert.ok(html.includes(art.src));
    }
  }
  assert.equal(urls.size,newlyCommissioned.size);
});

test('each commissioned v0.43.0 reference renders its dedicated card and detail image',()=>{
  assert.equal(newReleaseCommissioned.size,22);
  const urls=new Set();
  for(const id of newReleaseCommissioned){
    assert.ok(catalog.sources.some(source=>source.id===id),`Unknown listed source: ${id}`);
    const art=sourceArtwork({id});
    assert.ok(art.src);
    urls.add(art.src);
    for(const detail of [false,true]){
      const html=artworkCover({id,title:'Commissioned <reference>'},{detail});
      assert.ok(html.includes(detail?'detail-art':'source-art'));
      assert.ok(!html.includes('is-art-fallback'));
      assert.ok(html.includes('<img data-source-artwork'));
      assert.ok(html.includes(art.src));
    }
  }
  assert.equal(urls.size,22);
});

test('an unillustrated future source never silently borrows another source image',()=>{
  const source={id:'unknown:future-source',title:'Future <source>',tags:['메모리·검색']};
  assert.equal(sourceArtwork(source).src,null);
  for(const detail of [false,true]){
    const cover=artworkCover(source,{detail});
    assert.ok(cover.includes(detail?'detail-art':'source-art'));
    assert.ok(cover.includes('is-art-fallback'));
    assert.ok(!cover.includes('<img'));
    assert.ok(!cover.includes('Future <source>'));
  }
});

test('the five v0.53.0 covers retain the source and delivery provenance of each independent commission',()=>{
  const expected=[
    ['doi:10.18653/v1/d19-1382','paws-x','https://aclanthology.org/D19-1382/'],
    ['arxiv:2611.02017','switch-swe-paper','https://arxiv.org/abs/2611.02017'],
    ['github:google-research-datasets/paws','paws-dataset','https://github.com/google-research-datasets/paws'],
    ['github:miraclecsc/switch-swe','switch-swe-project','https://github.com/Miraclecsc/Switch-SWE'],
    ['github:simplistix/sybil','sybil','https://github.com/simplistix/sybil']
  ];
  const records=manifest.assets.slice(190,195);
  assert.equal(records.length,expected.length);
  assert.equal(new Set(records.map(record=>record.delivery.sourceSha256)).size,expected.length);
  for(const [offset,record] of records.entries()){
    const [id,slug,referenceUrl]=expected[offset];
    assert.equal(record.sourceId,id);
    const source=catalog.sources.find(item=>item.id===record.sourceId);
    assert.equal(record.index,191+offset);
    assert.equal(record.kind,source.kind);
    assert.equal(record.title,source.title);
    assert.equal(sourceArtwork(source).label,record.label);
    assert.equal(record.output,`media/cards/card-${record.index}-${slug}.webp`);
    assert.deepEqual(record.dimensions,[960,640]);
    assert.match(record.delivery.sourceSha256,/^[0-9a-f]{64}$/);
    assert.ok(record.generationReferenceUrls.includes(referenceUrl));
    if(avCatalogVersion==='v0.53.0') assert.deepEqual(record.generationEvidenceUrls,record.currentEvidenceUrls);
  }
});

test('the ten formerly unillustrated v0.52.0 and v0.28.0 references render their exact commissioned card and detail images',()=>{
  const records=manifest.assets.slice(180,190);
  assert.deepEqual(records.map(asset=>[asset.sourceId,asset.index,asset.output,asset.kind,asset.label]),
    completedCurrentArtwork.map(([id,index,slug,kind,label])=>[id,index,`media/cards/card-${index}-${slug}.webp`,kind,label]));
  for(const [id,index,slug,kind,label] of completedCurrentArtwork){
    const source=catalog.sources.find(source=>source.id===id);
    assert.ok(source,`Missing catalog source: ${id}`);
    assert.equal(source.kind,kind);
    const record=manifest.assets.find(asset=>asset.sourceId===id);
    assert.ok(record,`Missing commissioned artwork: ${id}`);
    const expected=new URL(`../media/cards/card-${index}-${slug}.webp`,import.meta.url).href;
    assert.equal(sourceArtwork(source).src,expected);
    assert.equal(sourceArtwork(source).label,label);
    assert.deepEqual(record.dimensions,[960,640]);
    assert.ok(record.factualConcept.trim());
    assert.ok(record.prompt.trim());
    const citations=source.uses.flatMap(use=>use.evidence.map(row=>row.url));
    assert.deepEqual(record.evidenceUrls,citations);
    assert.deepEqual(record.currentEvidenceUrls,citations);
    const baseCitations=source.uses
      .filter(use=>!['node-pg-defense','agentic-vault-decision-router'].includes(use.plugin)&&(!id.includes('about-rulesets')||use.plugin==='agentic-vault'))
      .flatMap(use=>use.evidence.map(row=>row.url));
    if(avCatalogVersion==='v0.52.0') assert.deepEqual(record.generationEvidenceUrls,baseCitations);
    else assert.deepEqual(record.generationEvidenceUrls.map(releasedFile),baseCitations.map(releasedFile));
    assert.deepEqual(record.delivery.sourceDimensions,[1536,1024]);
    assert.match(record.delivery.sourceSha256,/^[0-9a-f]{64}$/);
    assert.equal(record.delivery.quality,90);
    assert.equal(record.delivery.compressionLevel,6);
    assert.match(record.delivery.commandTemplate,/scale=960:640:flags=lanczos/);
    for(const detail of [false,true]){
      const html=artworkCover(source,{detail});
      assert.ok(html.includes(detail?'detail-art':'source-art'));
      assert.ok(!html.includes('is-art-fallback'));
      assert.ok(html.includes('<img data-source-artwork'));
      assert.ok(html.includes(`src="${expected}"`));
    }
  }
});

test('ECC and the connectome benchmark have their assigned artwork and generation evidence',()=>{
  const projects = [
    [196, 'github:affaan-m/ecc', 'ecc', 'HOOK WIRING'],
    [197, 'doi:10.5281/zenodo.24361690', 'connectome-folds', 'PAIRED FOLD RESULTS']
  ];
  const originalHashes = new Set();
  for (const [index, id, slug, label] of projects) {
    const source = catalog.sources.find(item => item.id === id);
    const record = manifest.assets.find(asset => asset.sourceId === id);
    assert.ok(record, `Missing artwork for ${id}`);
    assert.equal(record.index, index);
    assert.equal(record.kind, 'project');
    assert.equal(record.title, source.title);
    assert.equal(record.label, label);
    assert.equal(sourceArtwork(source).label, label);
    assert.equal(record.output, `media/cards/card-${index}-${slug}.webp`);
    assert.deepEqual(record.dimensions, [960, 640]);
    assert.match(record.delivery.sourceSha256, /^[0-9a-f]{64}$/);
    originalHashes.add(record.delivery.sourceSha256);
    if (avCatalogVersion === 'v0.54.0' && catalog.snapshots['semantic-crosscheck'].version === 'v0.30.0') {
      assert.deepEqual(record.generationEvidenceUrls, record.currentEvidenceUrls);
    }
  }
  assert.equal(originalHashes.size, projects.length);
});

test('the first 195 commissioned covers retain their immutable generation records',()=>{
  const records=manifest.assets.slice(0,195).map(asset=>Object.fromEntries(
    Object.entries(asset).filter(([key])=>!['evidenceUrls','currentEvidenceUrls'].includes(key))
  ));
  assert.equal(createHash('sha256').update(JSON.stringify(records)).digest('hex'),
    '653e968e8acad6396d15d1bb2163a3d33da7a12c6c124ea19fca3a9ec45f5893');
});

test('the new artwork preserves all first 180 generation records at the current citation snapshot',()=>{
  if(avCatalogVersion!=='v0.52.0'||catalog.snapshots['semantic-crosscheck'].version!=='v0.28.0') return;
  assert.equal(createHash('sha256').update(JSON.stringify(manifest.assets.slice(0,180))).digest('hex'),
    '22138e438e0758335e8466deabb9bbb3508d51559c43d1e0f0e98d21fca22680');
});

test('the eight formerly unillustrated v0.27.0 and v0.51.0 references render their exact commissioned card and detail images',()=>{
  const records=manifest.assets.slice(172,180);
  assert.deepEqual(records.map(asset=>[asset.sourceId,asset.index,asset.output]),completedLatestArtwork.map(([id,index,slug])=>[id,index,`media/cards/card-${index}-${slug}.webp`]));
  for(const [id,index,slug] of completedLatestArtwork){
    if(!catalog.sources.some(source=>source.id===id)){continue;}
    const source=catalog.sources.find(source=>source.id===id);
    assert.equal(source.kind,id.startsWith('url:')?'article':'project');
    const expected=new URL(`../media/cards/card-${index}-${slug}.webp`,import.meta.url).href;
    assert.equal(sourceArtwork(source).src,expected,`Missing dedicated artwork: ${id}`);
    const record=manifest.assets.find(asset=>asset.sourceId===id);
    assert.ok(record,`Missing commissioned artwork: ${id}`);
    assert.deepEqual(record.dimensions,[960,640]);
    assert.ok(record.factualConcept.trim());
    const citations=source.uses.flatMap(use=>use.evidence.map(row=>row.url));
    assert.deepEqual(record.evidenceUrls,citations);
    assert.deepEqual(record.currentEvidenceUrls,citations);
    // Generation records keep the citations the image was made from; agentic-vault rows move with each release,
    // and later cross-plugin uses (e.g. node-pg-defense) append to currentEvidenceUrls without rewriting generation history.
    if(avCatalogVersion==='v0.51.0') assert.deepEqual(record.generationEvidenceUrls,citations);
    else {
      const priorCitations=source.uses.filter(use=>['agentic-vault','semantic-crosscheck'].includes(use.plugin)).flatMap(use=>use.evidence.map(row=>row.url));
      assert.deepEqual(record.generationEvidenceUrls.map(pinnedFile),priorCitations.map(pinnedFile));
    }
    for(const detail of [false,true]){
      const html=artworkCover(source,{detail});
      assert.ok(html.includes(detail?'detail-art':'source-art'));
      assert.ok(!html.includes('is-art-fallback'));
      assert.ok(html.includes('<img data-source-artwork'));
      assert.ok(html.includes(`src="${expected}"`));
    }
  }
});

test('the twenty-three formerly unillustrated v0.31.0, v0.54.1 and v0.31.1 references render their exact commissioned card and detail images',()=>{
  const commissioned=[
    [198,'url:https://docs.npmjs.com/cli/v11/commands/npm-sbom','npm-sbom','article','LOCKFILE PACKAGE MANIFEST'],
    [199,'url:https://www.postgresql.org/docs/17/collation.html','pg-builtin-collation','article','IMMUTABLE CODEPOINT ORDER'],
    [200,'url:https://ecma-international.org/publications-and-standards/standards/ecma-424','ecma-424-cyclonedx','format','STANDARDIZED COMPONENT BILL'],
    [201,'url:https://reproducible-builds.org/specs/source-date-epoch','source-date-epoch','format','FROZEN BUILD TIMESTAMP'],
    [202,'url:https://www.unicode.org/reports/tr39','unicode-tr39','format','INVISIBLE GLYPH MECHANISMS'],
    [203,'doi:10.1002/stvr.1486','arcuri-briand-stats','paper','RANDOMIZED EFFECT SIZES'],
    [204,'doi:10.1162/089976698300017197','dietterich-classifier-tests','paper','PAIRED CLASSIFIER TRIALS'],
    [205,'arxiv:2106.09898','bad-characters-nlp','paper','IMPERCEPTIBLE TOKEN PERTURBATIONS'],
    [206,'doi:10.1145/3194164.3194186','cognitive-complexity-paper','paper','NESTED FLOW UNDERSTANDABILITY'],
    [207,'doi:10.1145/3243734.3243804','evaluating-fuzz-testing','paper','FUZZING EXPERIMENT HYGIENE'],
    [208,'doi:10.1002/(sici)1097-0258(19981130)17:22<2635::aid-sim954>3.0.co;2-c','newcombe-paired-ci','paper','PAIRED PROPORTION INTERVALS'],
    [209,'doi:10.1186/1471-2288-13-91','fagerland-mcnemar-midp','paper','DISCORDANT PAIR BALANCE'],
    [210,'url:https://www.usenix.org/conference/usenixsecurity23/presentation/boucher','trojan-source-bidi','paper','REVERSED DISPLAY ORDER'],
    [211,'github:astral-sh/ruff','astral-ruff','project','HIGH-SPEED SYNTAX LINTER'],
    [212,'github:astral-sh/ty','astral-ty','project','STATIC TYPE VERIFIER'],
    [213,'github:cyclonedx/cyclonedx-python','cyclonedx-python','project','PYTHON REQUIREMENT BOM'],
    [214,'github:jendrikseipp/vulture','vulture-dead-code','project','UNUSED CODE DETECTOR'],
    [215,'github:osprey-oss/deptry','deptry-dependencies','project','IMPORT DECLARATION HYGIENE'],
    [216,'github:pypa/pip-audit','pip-audit-advisories','project','DEPENDENCY ADVISORY SCAN'],
    [217,'github:quarylabs/sqruff','sqruff-sql-linter','project','POSTGRESQL DIALECT LINTER'],
    [218,'github:rhysd/actionlint','actionlint-workflows','project','WORKFLOW SYNTAX CHECKER'],
    [219,'github:rohaquinlop/complexipy','complexipy-hotspots','project','COMPLEXITY CEILING MONITOR'],
    [220,'github:zizmorcore/zizmor','zizmor-workflow-security','project','OFFLINE WORKFLOW AUDITOR']
  ];
  const records=manifest.assets.slice(197,220);
  assert.equal(records.length,commissioned.length);
  const sourceHashes=new Set();
  for(const [offset,[index,id,slug,kind,label]] of commissioned.entries()){
    const source=catalog.sources.find(item=>item.id===id);
    assert.ok(source,`Missing catalog source: ${id}`);
    assert.equal(source.kind,kind);
    const record=records[offset];
    assert.equal(record.index,index);
    assert.equal(record.sourceId,id);
    assert.equal(record.title,source.title);
    assert.equal(record.kind,kind);
    assert.equal(record.label,label);
    assert.equal(record.output,`media/cards/card-${index}-${slug}.webp`);
    assert.deepEqual(record.dimensions,[960,640]);
    assert.ok(record.factualConcept.trim());
    assert.ok(record.prompt.trim());
    assert.deepEqual(record.delivery.sourceDimensions,[1264,848]);
    assert.match(record.delivery.sourceSha256,/^[0-9a-f]{64}$/);
    sourceHashes.add(record.delivery.sourceSha256);
    assert.equal(record.delivery.quality,90);
    assert.equal(record.delivery.compressionLevel,6);
    assert.ok(record.generationReferenceUrls.includes(source.url));
    const citations=source.uses.flatMap(use=>use.evidence.map(row=>row.url));
    assert.deepEqual(record.evidenceUrls,citations);
    assert.deepEqual(record.currentEvidenceUrls,citations);
    if(avCatalogVersion==='v0.54.1'&&catalog.snapshots['semantic-crosscheck'].version==='v0.31.1'){
      assert.deepEqual(record.generationEvidenceUrls,citations);
    }
    const expected=new URL(`../media/cards/card-${index}-${slug}.webp`,import.meta.url).href;
    assert.equal(sourceArtwork(source).src,expected);
    assert.equal(sourceArtwork(source).label,label);
    for(const detail of [false,true]){
      const html=artworkCover(source,{detail});
      assert.ok(html.includes(detail?'detail-art':'source-art'));
      assert.ok(!html.includes('is-art-fallback'));
      assert.ok(html.includes('<img data-source-artwork'));
      assert.ok(html.includes(`src="${expected}"`));
    }
  }
  assert.equal(sourceHashes.size,commissioned.length);
});

test('the first 220 commissioned covers retain their immutable generation records',()=>{
  const records=manifest.assets.slice(0,220).map(asset=>Object.fromEntries(
    Object.entries(asset).filter(([key])=>!['evidenceUrls','currentEvidenceUrls'].includes(key))
  ));
  assert.equal(createHash('sha256').update(JSON.stringify(records)).digest('hex'),
    '3217b746f4e362ebb1e5571434da67f6767fe4dd5ed1f2718480d5a8f4c74ce3');
});

test('the nine newly commissioned covers retain their source assignments and independent originals',()=>{
  const ids=[
    'url:https://www.postgresql.org/docs/17/ddl-rowsecurity.html',
    'url:https://www.postgresql.org/docs/17/catalog-pg-index.html',
    'doi:10.1016/j.datak.2009.07.010',
    'doi:10.1214/23-sts894',
    'doi:10.1093/jrsssb/qkae011',
    'doi:10.1214/20-aos1991',
    'doi:10.1145/3689031.3696064',
    'github:ai3inc/foldboost',
    'github:seulee26/stock-team-harness'
  ];
  const records=manifest.assets.slice(220,229);
  assert.deepEqual(records.map(asset=>asset.sourceId),ids);
  const previousOriginals=new Set(manifest.assets.slice(0,220).map(asset=>asset.delivery?.sourceSha256));
  for(const [offset,record] of records.entries()){
    const index=221+offset;
    const source=catalog.sources.find(item=>item.id===record.sourceId);
    assert.equal(record.index,index);
    assert.equal(record.kind,source.kind);
    assert.equal(record.title,source.title);
    assert.equal(sourceArtwork(source).label,record.label);
    assert.match(record.output,new RegExp(`^media/cards/card-${index}-[a-z0-9-]+\\.webp$`));
    assert.deepEqual(record.dimensions,[960,640]);
    assert.match(record.delivery.sourceSha256,/^[0-9a-f]{64}$/);
    assert.ok(!previousOriginals.has(record.delivery.sourceSha256),`Reused original: ${source.id}`);
    previousOriginals.add(record.delivery.sourceSha256);
    if(avCatalogVersion==='v0.56.0'&&catalog.snapshots['semantic-crosscheck'].version==='v0.33.0'){
      assert.deepEqual(record.generationEvidenceUrls,record.currentEvidenceUrls);
    }
  }
});

test('the v0.57.0 opentoolsearch cover retains its dedicated artwork and provenance',()=>{
  const id='github:ai3inc/opentoolsearch';
  const source=catalog.sources.find(item=>item.id===id);
  assert.ok(source,`Missing catalog source: ${id}`);
  assert.equal(source.kind,'project');
  const record=manifest.assets.find(asset=>asset.sourceId===id);
  assert.ok(record,`Missing commissioned artwork: ${id}`);
  assert.equal(record.index,230);
  assert.equal(record.output,'media/cards/card-230-opentoolsearch.webp');
  assert.equal(record.label,'RERANKED RETRIEVAL HYGIENE');
  assert.deepEqual(record.dimensions,[960,640]);
  assert.deepEqual(record.delivery.sourceDimensions,[1264,848]);
  assert.match(record.delivery.sourceSha256,/^[0-9a-f]{64}$/);
  assert.ok(record.generationReferenceUrls.includes('https://github.com/ai3inc/opentoolsearch'));
  const previousOriginals=new Set(manifest.assets.slice(0,229).map(asset=>asset.delivery?.sourceSha256));
  assert.ok(!previousOriginals.has(record.delivery.sourceSha256),'Reused original for opentoolsearch');
  const expected=new URL(`../${record.output}`,import.meta.url).href;
  assert.equal(sourceArtwork(source).src,expected);
  assert.equal(sourceArtwork(source).label,'RERANKED RETRIEVAL HYGIENE');
  for(const detail of [false,true]){
    const html=artworkCover(source,{detail});
    assert.ok(!html.includes('is-art-fallback'));
    assert.ok(html.includes('<img data-source-artwork'));
    assert.ok(html.includes(`src="${expected}"`));
  }
});

test('the three v0.34.0 PostgreSQL 17 catalog covers retain their dedicated artwork and provenance',()=>{
  const commissioned=[
    [231,'url:https://www.postgresql.org/docs/17/catalog-pg-class.html','postgres-pg-class','RELATION CATALOG STATE'],
    [232,'url:https://www.postgresql.org/docs/17/catalog-pg-constraint.html','postgres-pg-constraint','UNVALIDATED CONSTRAINTS'],
    [233,'url:https://www.postgresql.org/docs/17/ddl-partitioning.html','postgres-table-partitioning','PARTITION RLS ASYMMETRY']
  ];
  const previousOriginals=new Set(manifest.assets.slice(0,230).map(asset=>asset.delivery?.sourceSha256));
  const newOriginals=new Set();
  for(const [index,id,slug,label] of commissioned){
    const source=catalog.sources.find(item=>item.id===id);
    assert.ok(source,`Missing catalog source: ${id}`);
    assert.equal(source.kind,'article');
    const record=manifest.assets.find(asset=>asset.sourceId===id);
    assert.ok(record,`Missing commissioned artwork: ${id}`);
    assert.equal(record.index,index);
    assert.equal(record.output,`media/cards/card-${index}-${slug}.webp`);
    assert.equal(record.label,label);
    assert.deepEqual(record.dimensions,[960,640]);
    assert.deepEqual(record.delivery.sourceDimensions,[1264,848]);
    assert.match(record.delivery.sourceSha256,/^[0-9a-f]{64}$/);
    assert.ok(!previousOriginals.has(record.delivery.sourceSha256),`Reused original: ${id}`);
    newOriginals.add(record.delivery.sourceSha256);
    assert.ok(record.generationReferenceUrls.includes(source.url));
    const expected=new URL(`../${record.output}`,import.meta.url).href;
    assert.equal(sourceArtwork(source).src,expected);
    assert.equal(sourceArtwork(source).label,label);
    for(const detail of [false,true]){
      const html=artworkCover(source,{detail});
      assert.ok(!html.includes('is-art-fallback'));
      assert.ok(html.includes('<img data-source-artwork'));
      assert.ok(html.includes(`src="${expected}"`));
    }
  }
  assert.equal(newOriginals.size,commissioned.length);
});

test('the six v0.58.0 paper covers retain their dedicated artwork and provenance',()=>{
  const commissioned=[
    [234,'arxiv:2611.28763','github-hidden-ipi','HIDDEN MARKUP INJECTION'],
    [235,'doi:10.2307/4615733','holm-bonferroni-1979','STEP-DOWN FWER CONTROL'],
    [236,'doi:10.1126/science.adi6000','prediction-powered-inference','PREDICTION-POWERED CI'],
    [237,'arxiv:2311.01453','ppi-plus-plus','POWER-TUNED ESTIMATOR'],
    [238,'arxiv:2601.18777','precise-ppi-eval','PROXY-AUGMENTED AUDIT'],
    [239,'arxiv:2611.24185','skillcfi-recovery','LEGAL RECOVERY PATHS']
  ];
  const previousOriginals=new Set(manifest.assets.slice(0,233).map(asset=>asset.delivery?.sourceSha256));
  const newOriginals=new Set();
  for(const [index,id,slug,label] of commissioned){
    const source=catalog.sources.find(item=>item.id===id);
    assert.ok(source,`Missing catalog source: ${id}`);
    assert.equal(source.kind,'paper');
    const record=manifest.assets.find(asset=>asset.sourceId===id);
    assert.ok(record,`Missing commissioned artwork: ${id}`);
    assert.equal(record.index,index);
    assert.equal(record.output,`media/cards/card-${index}-${slug}.webp`);
    assert.equal(record.label,label);
    assert.deepEqual(record.dimensions,[960,640]);
    assert.deepEqual(record.delivery.sourceDimensions,[1264,848]);
    assert.match(record.delivery.sourceSha256,/^[0-9a-f]{64}$/);
    assert.ok(!previousOriginals.has(record.delivery.sourceSha256),`Reused original: ${id}`);
    newOriginals.add(record.delivery.sourceSha256);
    // Holm (1979) was originally generated with the DOI URL at v0.58.0; v0.37.0 moved source.url to the live JSTOR page while keeping generationReferenceUrls immutable.
    assert.ok(
      record.generationReferenceUrls.includes(source.url) ||
      (id==='doi:10.2307/4615733'&&record.generationReferenceUrls.includes('https://doi.org/10.2307/4615733'))
    );
    const expected=new URL(`../${record.output}`,import.meta.url).href;
    assert.equal(sourceArtwork(source).src,expected);
    assert.equal(sourceArtwork(source).label,label);
    for(const detail of [false,true]){
      const html=artworkCover(source,{detail});
      assert.ok(!html.includes('is-art-fallback'));
      assert.ok(html.includes('<img data-source-artwork'));
      assert.ok(html.includes(`src="${expected}"`));
    }
  }
  assert.equal(newOriginals.size,commissioned.length);
});

test('the six v0.35.0 semantic-crosscheck covers retain their dedicated artwork and provenance',()=>{
  const commissioned=[
    [240,'url:https://www.postgresql.org/docs/17/sql-createview.html','article','postgres-create-view','VIEW SECURITY OPTIONS'],
    [241,'url:https://www.postgresql.org/docs/17/rules-privileges.html','article','postgres-rules-privileges','OWNER VS INVOKER ACCESS'],
    [242,'url:https://www.postgresql.org/docs/17/catalog-pg-database.html','article','postgres-pg-database','DB COLLATION VERSION'],
    [243,'url:https://www.postgresql.org/docs/17/catalog-pg-collation.html','article','postgres-pg-collation','COLUMN COLLATION DRIFT'],
    [244,'doi:10.1609/aaai.v39i11.33217','paper','danco-symmetry-breaking','LEXICOGRAPHIC SYMMETRY'],
    [245,'doi:10.1145/2950290.2950322','paper','kurtz-dominator-mutants','DOMINATOR SUBSUMPTION']
  ];
  const previousOriginals=new Set(manifest.assets.slice(0,239).map(asset=>asset.delivery?.sourceSha256));
  const newOriginals=new Set();
  for(const [index,id,kind,slug,label] of commissioned){
    const source=catalog.sources.find(item=>item.id===id);
    assert.ok(source,`Missing catalog source: ${id}`);
    assert.equal(source.kind,kind);
    const record=manifest.assets.find(asset=>asset.sourceId===id);
    assert.ok(record,`Missing commissioned artwork: ${id}`);
    assert.equal(record.index,index);
    assert.equal(record.output,`media/cards/card-${index}-${slug}.webp`);
    assert.equal(record.label,label);
    assert.deepEqual(record.dimensions,[960,640]);
    assert.deepEqual(record.delivery.sourceDimensions,[1264,848]);
    assert.match(record.delivery.sourceSha256,/^[0-9a-f]{64}$/);
    assert.ok(!previousOriginals.has(record.delivery.sourceSha256),`Reused original: ${id}`);
    newOriginals.add(record.delivery.sourceSha256);
    assert.ok(record.generationReferenceUrls.includes(source.url));
    const expected=new URL(`../${record.output}`,import.meta.url).href;
    assert.equal(sourceArtwork(source).src,expected);
    assert.equal(sourceArtwork(source).label,label);
    for(const detail of [false,true]){
      const html=artworkCover(source,{detail});
      assert.ok(!html.includes('is-art-fallback'));
      assert.ok(html.includes('<img data-source-artwork'));
      assert.ok(html.includes(`src="${expected}"`));
    }
  }
  assert.equal(newOriginals.size,commissioned.length);
});

test('the v0.59.0 agentic-vault openai/math cover retains its dedicated artwork and provenance',()=>{
  const commissioned=[
    [246,'github:openai/math','project','openai-math','PROOF ARTIFACT LIFECYCLE']
  ];
  const previousOriginals=new Set(manifest.assets.slice(0,245).map(asset=>asset.delivery?.sourceSha256));
  const newOriginals=new Set();
  for(const [index,id,kind,slug,label] of commissioned){
    const source=catalog.sources.find(item=>item.id===id);
    assert.ok(source,`Missing catalog source: ${id}`);
    assert.equal(source.kind,kind);
    const record=manifest.assets.find(asset=>asset.sourceId===id);
    assert.ok(record,`Missing commissioned artwork: ${id}`);
    assert.equal(record.index,index);
    assert.equal(record.output,`media/cards/card-${index}-${slug}.webp`);
    assert.equal(record.label,label);
    assert.deepEqual(record.dimensions,[960,640]);
    assert.deepEqual(record.delivery.sourceDimensions,[1264,848]);
    assert.match(record.delivery.sourceSha256,/^[0-9a-f]{64}$/);
    assert.ok(!previousOriginals.has(record.delivery.sourceSha256),`Reused original: ${id}`);
    newOriginals.add(record.delivery.sourceSha256);
    assert.ok(record.generationReferenceUrls.includes(source.url));
    const expected=new URL(`../${record.output}`,import.meta.url).href;
    assert.equal(sourceArtwork(source).src,expected);
    assert.equal(sourceArtwork(source).label,label);
    for(const detail of [false,true]){
      const html=artworkCover(source,{detail});
      assert.ok(!html.includes('is-art-fallback'));
      assert.ok(html.includes('<img data-source-artwork'));
      assert.ok(html.includes(`src="${expected}"`));
    }
  }
  assert.equal(newOriginals.size,commissioned.length);
});

test('the five v0.60.0 agentic-vault covers retain their dedicated artwork and provenance',()=>{
  const commissioned=[
    [247,'arxiv:2602.10498','paper','when-skills-lie','HIDDEN COMMENT FILTERING'],
    [248,'arxiv:2611.32195','paper','when-answering-is-administering','DENY RULE MONOTONICITY'],
    [249,'arxiv:2611.01976','paper','tool-update-gap','POST-TRUST HOOK HASH DRIFT'],
    [250,'arxiv:2605.14478','paper','stale-repository-context','STALE RETRIEVAL EXCLUSION'],
    [251,'github:ccf/agentcairn','project','ccf-agentcairn','VAULT CAIRN RETIREMENT']
  ];
  const previousOriginals=new Set(manifest.assets.slice(0,246).map(asset=>asset.delivery?.sourceSha256));
  const newOriginals=new Set();
  for(const [index,id,kind,slug,label] of commissioned){
    const source=catalog.sources.find(item=>item.id===id);
    assert.ok(source,`Missing catalog source: ${id}`);
    assert.equal(source.kind,kind);
    const record=manifest.assets.find(asset=>asset.sourceId===id);
    assert.ok(record,`Missing commissioned artwork: ${id}`);
    assert.equal(record.index,index);
    assert.equal(record.output,`media/cards/card-${index}-${slug}.webp`);
    assert.equal(record.label,label);
    assert.deepEqual(record.dimensions,[960,640]);
    assert.deepEqual(record.delivery.sourceDimensions,[1264,848]);
    assert.match(record.delivery.sourceSha256,/^[0-9a-f]{64}$/);
    assert.ok(!previousOriginals.has(record.delivery.sourceSha256),`Reused original: ${id}`);
    newOriginals.add(record.delivery.sourceSha256);
    assert.ok(record.generationReferenceUrls.includes(source.url));
    const expected=new URL(`../${record.output}`,import.meta.url).href;
    assert.equal(sourceArtwork(source).src,expected);
    assert.equal(sourceArtwork(source).label,label);
    for(const detail of [false,true]){
      const html=artworkCover(source,{detail});
      assert.ok(!html.includes('is-art-fallback'));
      assert.ok(html.includes('<img data-source-artwork'));
      assert.ok(html.includes(`src="${expected}"`));
    }
  }
  assert.equal(newOriginals.size,commissioned.length);
});

test('the seventeen v0.2.0+docs node-pg-defense covers retain their dedicated artwork and provenance',()=>{
  const commissioned=[
    [252,'doi:10.1145/1111037.1111070','paper','su-wassermann-sqli','SYNTACTIC VALUE ISOLATION'],
    [253,'arxiv:2604.01131','paper','js-obfuscation-static-analysis','STATIC BLIND SPOT AUDIT'],
    [254,'github:owasp/asvs','project','owasp-asvs','VERIFICATION STANDARD TIERS'],
    [255,'github:brianc/node-postgres','project','node-postgres','PARAMETERIZED WIRE CLIENT'],
    [256,'github:pgbouncer/pgbouncer','project','pgbouncer','TRANSACTION POOL RELAY'],
    [257,'github:ts-safeql/safeql','project','ts-safeql','SCHEMA-CHECKED SQL TYPES'],
    [258,'github:pgaudit/pgaudit','project','pgaudit','SESSION AUDIT LEDGER'],
    [259,'url:https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html','article','owasp-sqli-cheatsheet','DEFENSE-IN-DEPTH LAYERS'],
    [260,'url:https://www.postgresql.org/docs/17/protocol-flow.html','article','postgres-protocol-flow','EXTENDED QUERY PROTOCOL'],
    [261,'url:https://www.postgresql.org/docs/17/plpgsql-statements.html','article','postgres-plpgsql-dynamic','DYNAMIC FORMAT BINDING'],
    [262,'url:https://www.postgresql.org/docs/17/sql-createfunction.html','article','postgres-create-function','DEFINER SEARCH PATH LOCK'],
    [263,'url:https://www.postgresql.org/support/security/CVE-2024-4317','article','postgres-cve-2024-4317','POST-UPGRADE SQL REMEDIATION'],
    [264,'url:https://www.postgresql.org/docs/17/sql-copy.html','article','postgres-copy-program','SERVER FILE & PROGRAM GATE'],
    [265,'url:https://www.postgresql.org/docs/17/dblink.html','article','postgres-dblink','OUTBOUND EXTENSION BOUNDARY'],
    [266,'url:https://www.postgresql.org/docs/17/role-attributes.html','article','postgres-role-attributes','PRIVILEGED ROLE ATTRIBUTES'],
    [267,'url:https://www.postgresql.org/docs/17/predefined-roles.html','article','postgres-predefined-roles','PREDEFINED ROLE CAPABILITIES'],
    [268,'url:https://www.postgresql.org/docs/17/sql-altersystem.html','article','postgres-alter-system','PARAMETER DELEGATION LOCK']
  ];
  const previousOriginals=new Set(manifest.assets.slice(0,251).map(asset=>asset.delivery?.sourceSha256));
  const newOriginals=new Set();
  for(const [index,id,kind,slug,label] of commissioned){
    const source=catalog.sources.find(item=>item.id===id);
    assert.ok(source,`Missing catalog source: ${id}`);
    assert.equal(source.kind,kind);
    const record=manifest.assets.find(asset=>asset.sourceId===id);
    assert.ok(record,`Missing commissioned artwork: ${id}`);
    assert.equal(record.index,index);
    assert.equal(record.output,`media/cards/card-${index}-${slug}.webp`);
    assert.equal(record.label,label);
    assert.deepEqual(record.dimensions,[960,640]);
    assert.deepEqual(record.delivery.sourceDimensions,[1264,848]);
    assert.match(record.delivery.sourceSha256,/^[0-9a-f]{64}$/);
    assert.ok(!previousOriginals.has(record.delivery.sourceSha256),`Reused original: ${id}`);
    newOriginals.add(record.delivery.sourceSha256);
    assert.ok(record.generationReferenceUrls.includes(source.url));
    const expected=new URL(`../${record.output}`,import.meta.url).href;
    assert.equal(sourceArtwork(source).src,expected);
    assert.equal(sourceArtwork(source).label,label);
    for(const detail of [false,true]){
      const html=artworkCover(source,{detail});
      assert.ok(!html.includes('is-art-fallback'));
      assert.ok(html.includes('<img data-source-artwork'));
      assert.ok(html.includes(`src="${expected}"`));
    }
  }
  assert.equal(newOriginals.size,commissioned.length);
});

test('the eight v0.37.0 semantic-crosscheck covers retain their dedicated artwork and provenance',()=>{
  const commissioned=[
    [269,'url:https://www.postgresql.org/docs/17/xfunc-volatility.html','article','postgres-xfunc-volatility','VOLATILITY CATEGORIES'],
    [270,'url:https://www.postgresql.org/docs/17/catalog-pg-proc.html','article','postgres-pg-proc','PROCEDURE CATALOG STATE'],
    [271,'url:https://www.postgresql.org/docs/17/catalog-pg-rewrite.html','article','postgres-pg-rewrite','VIEW REWRITE RULES'],
    [272,'url:https://www.postgresql.org/docs/17/catalog-pg-depend.html','article','postgres-pg-depend','CATALOG DEPENDENCY GRAPH'],
    [273,'url:https://www.postgresql.org/docs/17/catalog-pg-attribute.html','article','postgres-pg-attribute','GENERATED COLUMN ATTRIBUTES'],
    [274,'github:mfvanek/pg-index-health','project','pg-index-health','INVALID INDEX HYGIENE'],
    [275,'doi:10.1109/32.988498','paper','zeller-delta-debugging','DELTA DEBUGGING CHUNKS'],
    [276,'arxiv:2601.04689','paper','ddmin-loc','SPECTRUM DELTA REDUCTION']
  ];
  const previousOriginals=new Set(manifest.assets.slice(0,268).map(asset=>asset.delivery?.sourceSha256));
  const newOriginals=new Set();
  for(const [index,id,kind,slug,label] of commissioned){
    const source=catalog.sources.find(item=>item.id===id);
    assert.ok(source,`Missing catalog source: ${id}`);
    assert.equal(source.kind,kind);
    const record=manifest.assets.find(asset=>asset.sourceId===id);
    assert.ok(record,`Missing commissioned artwork: ${id}`);
    assert.equal(record.index,index);
    assert.equal(record.output,`media/cards/card-${index}-${slug}.webp`);
    assert.equal(record.label,label);
    assert.deepEqual(record.dimensions,[960,640]);
    assert.deepEqual(record.delivery.sourceDimensions,[1264,848]);
    assert.match(record.delivery.sourceSha256,/^[0-9a-f]{64}$/);
    assert.ok(!previousOriginals.has(record.delivery.sourceSha256),`Reused original: ${id}`);
    newOriginals.add(record.delivery.sourceSha256);
    assert.ok(record.generationReferenceUrls.includes(source.url));
    const expected=new URL(`../${record.output}`,import.meta.url).href;
    assert.equal(sourceArtwork(source).src,expected);
    assert.equal(sourceArtwork(source).label,label);
    for(const detail of [false,true]){
      const html=artworkCover(source,{detail});
      assert.ok(!html.includes('is-art-fallback'));
      assert.ok(html.includes('<img data-source-artwork'));
      assert.ok(html.includes(`src="${expected}"`));
    }
  }
  assert.equal(newOriginals.size,commissioned.length);
});

test('the ten v0.61.0 agentic-vault covers retain their dedicated artwork and provenance',()=>{
  const commissioned=[
    [277,'url:https://nvd.nist.gov/vuln/detail/CVE-2025-59536','article','cve-2025-59536','PRE-TRUST SETTINGS GATE'],
    [278,'url:https://nvd.nist.gov/vuln/detail/CVE-2026-21852','article','cve-2026-21852','ENV ENDPOINT OVERRIDE'],
    [279,'url:https://nvd.nist.gov/vuln/detail/CVE-2025-54136','article','cve-2025-54136','MCP MANIFEST DRIFT'],
    [280,'github:perufitlife/dotclaude-security','project','dotclaude-security','DOTCLAUDE POLICY AUDIT'],
    [281,'arxiv:2610.13227','paper','cross-session-artifacts','CROSS-SESSION ARTIFACT FILTER'],
    [282,'arxiv:2603.12277','paper','prompt-injection-role-confusion','ROLE BOUNDARY SANITIZATION'],
    [283,'arxiv:2507.06185','paper','hidden-prompts-manuscripts','LINE-PRESERVING SANITIZER'],
    [284,'arxiv:2606.15828','paper','agents-md-smells','INSTRUCTION FILE HYGIENE'],
    [285,'arxiv:2604.03081','paper','skill-supply-chain-ddipe','SKILL DDIPE QUARANTINE'],
    [286,'github:cisco-ai-defense/skill-scanner','project','cisco-skill-scanner','STATIC SKILL SCANNER']
  ];
  const previousOriginals=new Set(manifest.assets.slice(0,276).map(asset=>asset.delivery?.sourceSha256));
  const newOriginals=new Set();
  for(const [index,id,kind,slug,label] of commissioned){
    const source=catalog.sources.find(item=>item.id===id);
    assert.ok(source,`Missing catalog source: ${id}`);
    assert.equal(source.kind,kind);
    const record=manifest.assets.find(asset=>asset.sourceId===id);
    assert.ok(record,`Missing commissioned artwork: ${id}`);
    assert.equal(record.index,index);
    assert.equal(record.output,`media/cards/card-${index}-${slug}.webp`);
    assert.equal(record.label,label);
    assert.deepEqual(record.dimensions,[960,640]);
    assert.deepEqual(record.delivery.sourceDimensions,[1264,848]);
    assert.match(record.delivery.sourceSha256,/^[0-9a-f]{64}$/);
    assert.ok(!previousOriginals.has(record.delivery.sourceSha256),`Reused original: ${id}`);
    newOriginals.add(record.delivery.sourceSha256);
    assert.ok(record.generationReferenceUrls.includes(source.url));
    const expected=new URL(`../${record.output}`,import.meta.url).href;
    assert.equal(sourceArtwork(source).src,expected);
    assert.equal(sourceArtwork(source).label,label);
    for(const detail of [false,true]){
      const html=artworkCover(source,{detail});
      assert.ok(!html.includes('is-art-fallback'));
      assert.ok(html.includes('<img data-source-artwork'));
      assert.ok(html.includes(`src="${expected}"`));
    }
  }
  assert.equal(newOriginals.size,commissioned.length);
});

test('the thirty-five v0.4.0 node-pg-defense covers retain their dedicated artwork and provenance',()=>{
  const commissioned=[
    [287,'github:porsager/postgres','project','postgres-js','TAGGED TEMPLATE ISOLATION'],
    [288,'github:gajus/slonik','project','slonik','TYPED QUERY INTERCEPTOR'],
    [289,'github:kysely-org/kysely','project','kysely','TYPED BUILDER ESCAPE HATCH'],
    [290,'github:drizzle-team/drizzle-orm','project','drizzle-orm','DRIZZLE IDENTIFIER GUARD'],
    [291,'github:vitaly-t/pg-promise','project','pg-promise','PROMISE QUERY FORMATTER'],
    [292,'github:datalanche/node-pg-format','project','node-pg-format','ARCHIVED STRING FORMATTER'],
    [293,'github:timescale/pgspot','project','pgspot','SQL SCRIPT SPOT CHECKER'],
    [294,'github:supabase/splinter','project','splinter','SCHEMA LINT ADVISOR'],
    [295,'github:github/codeql','project','codeql','SEMANTIC SINK DATAFLOW'],
    [296,'github:semgrep/semgrep-rules','project','semgrep-rules','PATTERN RULE TEMPLATES'],
    [297,'url:https://cheatsheetseries.owasp.org/cheatsheets/Database_Security_Cheat_Sheet.html','article','owasp-db-security','DATABASE SECURITY LAYERS'],
    [298,'url:https://cheatsheetseries.owasp.org/cheatsheets/Transport_Layer_Security_Cheat_Sheet.html','article','owasp-tls','CERTIFICATE CHAIN ENFORCEMENT'],
    [299,'url:https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html','article','owasp-secrets','EXTERNALIZED SECRET VAULT'],
    [300,'url:https://www.postgresql.org/docs/17/ssl-tcp.html','article','pg17-ssl-tcp','VERIFIED TLS TRANSPORT'],
    [301,'url:https://www.postgresql.org/docs/17/auth-pg-hba-conf.html','article','pg17-hba-conf','HOST-BASED AUTH MATRIX'],
    [302,'url:https://www.postgresql.org/docs/17/auth-password.html','article','pg17-auth-password','SCRAM PASSWORD EXCHANGE'],
    [303,'url:https://www.postgresql.org/docs/17/logicaldecoding-explanation.html','article','pg17-logical-decoding','LOGICAL DECODING BOUNDARY'],
    [304,'url:https://node-postgres.com/features/ssl','article','node-postgres-ssl','CLIENT SSL VERIFY-FULL'],
    [305,'url:https://knvd.krcert.or.kr/info/cve','article','kisa-knvd','NATIONAL CVE CATALOG'],
    [306,'url:https://www.postgresql.org/support/security/CVE-2025-1094','article','cve-2025-1094','INVALID UTF-8 QUOTING GAP'],
    [307,'url:https://www.postgresql.org/support/security/CVE-2025-8714','article','cve-2025-8714','UNTRUSTED DUMP EXECUTION'],
    [308,'url:https://www.postgresql.org/support/security/CVE-2025-8715','article','cve-2025-8715','OBJECT NAME NEWLINE SPLIT'],
    [309,'url:https://www.postgresql.org/support/security/CVE-2026-18408','article','cve-2026-18408','UNRESTRICT GUARD BYPASS'],
    [310,'url:https://www.postgresql.org/support/security/CVE-2026-6471','article','cve-2026-6471','DECODING PLUGIN DLOPEN GATE'],
    [311,'url:https://www.postgresql.org/support/security/CVE-2026-15741','article','cve-2026-15741','EXTRACT DEPARSER INJECTION'],
    [312,'url:https://www.postgresql.org/support/security/CVE-2026-120154','article','cve-2026-120154','UPSERT RLS READ BYPASS'],
    [313,'url:https://nvd.nist.gov/vuln/detail/CVE-2026-107350','article','cve-2026-107350','PGBOUNCER SCRAM BYPASS'],
    [314,'url:https://nvd.nist.gov/vuln/detail/CVE-2025-29744','article','cve-2025-29744','DOUBLE-DASH COMMENT SPLIT'],
    [315,'url:https://nvd.nist.gov/vuln/detail/CVE-2026-39356','article','cve-2026-39356','ESCAPENAME DELIMITER BREAK'],
    [316,'url:https://nvd.nist.gov/vuln/detail/CVE-2026-30951','article','cve-2026-30951','JSONB CAST SPLIT INJECTION'],
    [317,'url:https://nvd.nist.gov/vuln/detail/CVE-2026-34220','article','cve-2026-34220','RAW FRAGMENT OBJECT TRAP'],
    [318,'url:https://nvd.nist.gov/vuln/detail/CVE-2026-44680','article','cve-2026-44680','RUNTIME IDENTIFIER SWITCHYARD'],
    [319,'url:https://nvd.nist.gov/vuln/detail/CVE-2026-84993','article','cve-2026-84993','SORT DIRECTION LOCKOUT'],
    [320,'url:https://nvd.nist.gov/vuln/detail/CVE-2026-104872','article','cve-2026-104872','TELEMETRY CREDENTIAL REDACTION'],
    [321,'url:https://nvd.nist.gov/vuln/detail/CVE-2025-48757','article','cve-2025-48757','MISSING RLS TENANT VAULT']
  ];
  const previousOriginals=new Set(manifest.assets.slice(0,286).map(asset=>asset.delivery?.sourceSha256));
  const newOriginals=new Set();
  for(const [index,id,kind,slug,label] of commissioned){
    const source=catalog.sources.find(item=>item.id===id);
    assert.ok(source,`Missing catalog source: ${id}`);
    assert.equal(source.kind,kind);
    const record=manifest.assets.find(asset=>asset.sourceId===id);
    assert.ok(record,`Missing commissioned artwork: ${id}`);
    assert.equal(record.index,index);
    assert.equal(record.output,`media/cards/card-${index}-${slug}.webp`);
    assert.equal(record.label,label);
    assert.deepEqual(record.dimensions,[960,640]);
    assert.deepEqual(record.delivery.sourceDimensions,[1264,848]);
    assert.match(record.delivery.sourceSha256,/^[0-9a-f]{64}$/);
    assert.ok(!previousOriginals.has(record.delivery.sourceSha256),`Reused original: ${id}`);
    newOriginals.add(record.delivery.sourceSha256);
    assert.ok(record.generationReferenceUrls.includes(source.url));
    const expected=new URL(`../${record.output}`,import.meta.url).href;
    assert.equal(sourceArtwork(source).src,expected);
    assert.equal(sourceArtwork(source).label,label);
    for(const detail of [false,true]){
      const html=artworkCover(source,{detail});
      assert.ok(!html.includes('is-art-fallback'));
      assert.ok(html.includes('<img data-source-artwork'));
      assert.ok(html.includes(`src="${expected}"`));
    }
  }
  assert.equal(newOriginals.size,commissioned.length);
});

test('the tri-axis shirudo cover retains its dedicated artwork and provenance',()=>{
  const previousOriginals=new Set(manifest.assets.slice(0,321).map(asset=>asset.delivery?.sourceSha256));
  const id='github:shirudo-dev/shirudo';
  const source=catalog.sources.find(item=>item.id===id);
  assert.ok(source,`Missing catalog source: ${id}`);
  assert.equal(source.kind,'project');
  assert.equal(source.uses.length,3);
  const record=manifest.assets.find(asset=>asset.sourceId===id);
  assert.ok(record,`Missing commissioned artwork: ${id}`);
  assert.equal(record.index,322);
  assert.equal(record.output,'media/cards/card-322-shirudo.webp');
  assert.equal(record.label,'ADVERSARIAL AUDIT GATE');
  assert.deepEqual(record.dimensions,[960,640]);
  assert.deepEqual(record.delivery.sourceDimensions,[1264,848]);
  assert.match(record.delivery.sourceSha256,/^[0-9a-f]{64}$/);
  assert.ok(!previousOriginals.has(record.delivery.sourceSha256),`Reused original: ${id}`);
  assert.ok(record.generationReferenceUrls.includes(source.url));
  const expected=new URL(`../${record.output}`,import.meta.url).href;
  assert.equal(sourceArtwork(source).src,expected);
  assert.equal(sourceArtwork(source).label,'ADVERSARIAL AUDIT GATE');
  for(const detail of [false,true]){
    const html=artworkCover(source,{detail});
    assert.ok(!html.includes('is-art-fallback'));
    assert.ok(html.includes('<img data-source-artwork'));
    assert.ok(html.includes(`src="${expected}"`));
  }
});

test('the ten Agentic Vault v0.63.0 covers retain dedicated artwork and provenance',()=>{
  const commissioned=[
    [323,'arxiv:2611.29546','paper','parsegap','PARSER GAP ALIGNMENT'],
    [324,'url:https://nvd.nist.gov/vuln/detail/CVE-2025-61260','article','cve-2025-61260','PROJECT CONFIG ISOLATION'],
    [325,'url:https://nvd.nist.gov/vuln/detail/CVE-2025-54135','article','cve-2025-54135','WORKSPACE MANIFEST LOCK'],
    [326,'url:https://nvd.nist.gov/vuln/detail/CVE-2025-53773','article','cve-2025-53773','AUTO-APPROVE CIRCUIT BREAK'],
    [327,'arxiv:2611.02611','paper','owasp-mcp-top10','TEN-SLOT TOOL INSPECTOR'],
    [328,'arxiv:2611.06585','paper','signed-sealed-leaked','SEALED ENVELOPE AUDIT'],
    [329,'github:paulgb/emoji-encoder','project','emoji-encoder','INVISIBLE GLYPH SIEVE'],
    [330,'arxiv:2611.11571','paper','untrusted-model','UNTRUSTED COMPONENT BULKHEAD'],
    [331,'arxiv:2611.06545','paper','summaries-instructions','SUMMARY DIRECTIVE FILTER'],
    [332,'arxiv:2611.03223','paper','compaction-compliance','COMPACTION RULE PRESERVATION']
  ];
  const previousOriginals=new Set(manifest.assets.slice(0,322).map(asset=>asset.delivery?.sourceSha256));
  const newOriginals=new Set();
  for(const [index,id,kind,slug,label] of commissioned){
    const source=catalog.sources.find(item=>item.id===id);
    assert.ok(source,`Missing catalog source: ${id}`);
    assert.equal(source.kind,kind);
    const record=manifest.assets.find(asset=>asset.sourceId===id);
    assert.ok(record,`Missing commissioned artwork: ${id}`);
    assert.equal(record.index,index);
    assert.equal(record.output,`media/cards/card-${index}-${slug}.webp`);
    assert.equal(record.label,label);
    assert.deepEqual(record.dimensions,[960,640]);
    assert.deepEqual(record.delivery.sourceDimensions,[1264,848]);
    assert.match(record.delivery.sourceSha256,/^[0-9a-f]{64}$/);
    assert.ok(!previousOriginals.has(record.delivery.sourceSha256),`Reused original: ${id}`);
    newOriginals.add(record.delivery.sourceSha256);
    assert.ok(record.generationReferenceUrls.includes(source.url));
    const expected=new URL(`../${record.output}`,import.meta.url).href;
    assert.equal(sourceArtwork(source).src,expected);
    assert.equal(sourceArtwork(source).label,label);
    for(const detail of [false,true]){
      const html=artworkCover(source,{detail});
      assert.ok(!html.includes('is-art-fallback'));
      assert.ok(html.includes('<img data-source-artwork'));
      assert.ok(html.includes(`src="${expected}"`));
    }
  }
  assert.equal(newOriginals.size,commissioned.length);
});

test('the twelve Semantic Crosscheck v0.39.0 covers retain dedicated artwork and provenance',()=>{
  const commissioned=[
    [333,'url:https://www.postgresql.org/docs/17/libpq-connect.html','article','pg17-libpq-connect','DSN SECURITY KEYWAY'],
    [334,'url:https://www.postgresql.org/docs/17/libpq-envars.html','article','pg17-libpq-envars','PG ENVIRONMENT GUARD'],
    [335,'url:https://www.postgresql.org/docs/17/catalog-pg-trigger.html','article','pg17-pg-trigger','DISABLED TRIGGER ESCAPEMENT'],
    [336,'url:https://www.postgresql.org/docs/17/rules-materializedviews.html','article','pg17-materialized-views','UNPOPULATED MV CHAIN'],
    [337,'url:https://www.postgresql.org/docs/17/functions-math.html','article','pg17-functions-math','GAUSSIAN VOLATILITY BLOCK'],
    [338,'url:https://www.postgresql.org/docs/17/functions-sequence.html','article','pg17-functions-sequence','SEQUENCE STATE DETENT'],
    [339,'url:https://www.postgresql.org/docs/17/ddl-constraints.html','article','pg17-ddl-constraints','DISTINCT NULL CONSTRAINT'],
    [340,'url:https://www.postgresql.org/docs/18/catalog-pg-constraint.html','article','pg18-pg-constraint','UNENFORCED CHECK CALIPER'],
    [341,'url:https://www.postgresql.org/docs/18/ddl-generated-columns.html','article','pg18-generated-columns','VIRTUAL READ PROJECTION'],
    [342,'url:https://www.postgresql.org/docs/18/functions-uuid.html','article','pg18-functions-uuid','MONOTONIC UUID ENTROPY'],
    [343,'arxiv:2611.20969','paper','autodidact','DEPENDENCY CLOSURE PRUNING'],
    [344,'arxiv:2610.36418','paper','disposable-app-integrity','DATABASE INVARIANT PLINTH']
  ];
  const previousOriginals=new Set(manifest.assets.slice(0,332).map(asset=>asset.delivery?.sourceSha256));
  const newOriginals=new Set();
  for(const [index,id,kind,slug,label] of commissioned){
    const source=catalog.sources.find(item=>item.id===id);
    assert.ok(source,`Missing catalog source: ${id}`);
    assert.equal(source.kind,kind);
    const record=manifest.assets.find(asset=>asset.sourceId===id);
    assert.ok(record,`Missing commissioned artwork: ${id}`);
    assert.equal(record.index,index);
    assert.equal(record.output,`media/cards/card-${index}-${slug}.webp`);
    assert.equal(record.label,label);
    assert.deepEqual(record.dimensions,[960,640]);
    assert.deepEqual(record.delivery.sourceDimensions,[1264,848]);
    assert.match(record.delivery.sourceSha256,/^[0-9a-f]{64}$/);
    assert.ok(!previousOriginals.has(record.delivery.sourceSha256),`Reused original: ${id}`);
    newOriginals.add(record.delivery.sourceSha256);
    assert.ok(record.generationReferenceUrls.includes(source.url));
    const expected=new URL(`../${record.output}`,import.meta.url).href;
    assert.equal(sourceArtwork(source).src,expected);
    assert.equal(sourceArtwork(source).label,label);
    for(const detail of [false,true]){
      const html=artworkCover(source,{detail});
      assert.ok(!html.includes('is-art-fallback'));
      assert.ok(html.includes('<img data-source-artwork'));
      assert.ok(html.includes(`src="${expected}"`));
    }
  }
  assert.equal(newOriginals.size,commissioned.length);
});


test('the eleven Agentic Vault v0.64.0 covers retain dedicated artwork and provenance',()=>{
  const commissioned=[
    [345,'url:https://nvd.nist.gov/vuln/detail/CVE-2025-58160','article','cve-2025-58160-ansi-terminal','OPTICAL ESCAPE BAFFLE'],
    [346,'url:https://nvd.nist.gov/vuln/detail/CVE-2025-32711','article','cve-2025-32711-echoleak','ACOUSTIC RIPPLE BAFFLE'],
    [347,'arxiv:2509.10540','paper','arxiv-2509-10540-echoleak-paper','PARTITIONED GLASS CHAMBERS'],
    [348,'url:https://nvd.nist.gov/vuln/detail/CVE-2026-26268','article','cve-2026-26268-git-config-rce','ARRESTED SWITCH SPUR'],
    [349,'url:https://nvd.nist.gov/vuln/detail/CVE-2025-48384','article','cve-2025-48384-gitmodules-cr','OFFSET COPPER SHIM'],
    [350,'url:https://nvd.nist.gov/vuln/detail/CVE-2025-6514','article','cve-2025-6514-mcp-remote','ISOLATED BRIDGE SPAN'],
    [351,'url:https://nvd.nist.gov/vuln/detail/CVE-2025-59828','article','cve-2025-59828-yarn-autoload','HALTED LOOM FILAMENT'],
    [352,'url:https://nvd.nist.gov/vuln/detail/CVE-2025-64755','article','cve-2025-64755-sed-file-write','SEALED BYPASS MANIFOLD'],
    [353,'arxiv:2607.21642','paper','arxiv-2607-21642-care','INLINE GATE PRISM'],
    [354,'arxiv:2610.36108','paper','arxiv-2610-36108-log-to-leak','REVEALED OVERFLOW CONDUIT'],
    [355,'github:nvidia/skillspector','project','nvidia-skillspector','ASSAY GRID LOUPE']
  ];
  const previousOriginals=new Set(manifest.assets.slice(0,344).map(asset=>asset.delivery?.sourceSha256));
  const newOriginals=new Set();
  for(const [index,id,kind,slug,label] of commissioned){
    const source=catalog.sources.find(item=>item.id===id);
    assert.ok(source,`Missing catalog source: ${id}`);
    assert.equal(source.kind,kind);
    const record=manifest.assets.find(asset=>asset.sourceId===id);
    assert.ok(record,`Missing commissioned artwork: ${id}`);
    assert.equal(record.index,index);
    assert.equal(record.output,`media/cards/card-${index}-${slug}.webp`);
    assert.equal(record.label,label);
    assert.deepEqual(record.dimensions,[960,640]);
    assert.deepEqual(record.delivery.sourceDimensions,[1264,848]);
    assert.match(record.delivery.sourceSha256,/^[0-9a-f]{64}$/);
    assert.ok(!previousOriginals.has(record.delivery.sourceSha256),`Reused original: ${id}`);
    newOriginals.add(record.delivery.sourceSha256);
    assert.ok(record.generationReferenceUrls.includes(source.url));
    const expected=new URL(`../${record.output}`,import.meta.url).href;
    assert.equal(sourceArtwork(source).src,expected);
    assert.equal(sourceArtwork(source).label,label);
    for(const detail of [false,true]){
      const html=artworkCover(source,{detail});
      assert.ok(!html.includes('is-art-fallback'));
      assert.ok(html.includes('<img data-source-artwork'));
      assert.ok(html.includes(`src="${expected}"`));
    }
  }
  assert.equal(newOriginals.size,commissioned.length);
});


test('the Agentic Vault v0.65.0 morluto/rea cover retains dedicated artwork and provenance',()=>{
  const commissioned=[
    [356,'github:morluto/rea','project','morluto-rea','SPLIT-BARREL DECODER STAGE']
  ];
  const previousOriginals=new Set(manifest.assets.slice(0,355).map(asset=>asset.delivery?.sourceSha256));
  const newOriginals=new Set();
  for(const [index,id,kind,slug,label] of commissioned){
    const source=catalog.sources.find(item=>item.id===id);
    assert.ok(source,`Missing catalog source: ${id}`);
    assert.equal(source.kind,kind);
    const record=manifest.assets.find(asset=>asset.sourceId===id);
    assert.ok(record,`Missing commissioned artwork: ${id}`);
    assert.equal(record.index,index);
    assert.equal(record.output,`media/cards/card-${index}-${slug}.webp`);
    assert.equal(record.label,label);
    assert.deepEqual(record.dimensions,[960,640]);
    assert.deepEqual(record.delivery.sourceDimensions,[1264,848]);
    assert.match(record.delivery.sourceSha256,/^[0-9a-f]{64}$/);
    assert.ok(!previousOriginals.has(record.delivery.sourceSha256),`Reused original: ${id}`);
    newOriginals.add(record.delivery.sourceSha256);
    assert.ok(record.generationReferenceUrls.includes(source.url));
    const expected=new URL(`../${record.output}`,import.meta.url).href;
    assert.equal(sourceArtwork(source).src,expected);
    assert.equal(sourceArtwork(source).label,label);
    for(const detail of [false,true]){
      const html=artworkCover(source,{detail});
      assert.ok(!html.includes('is-art-fallback'));
      assert.ok(html.includes('<img data-source-artwork'));
      assert.ok(html.includes(`src="${expected}"`));
    }
  }
  assert.equal(newOriginals.size,commissioned.length);
});


test('the Agentic Vault v0.66.0 Sakana AI covers retain dedicated artwork and provenance',()=>{
  const commissioned=[
    [368,'github:sakanaai/plastic-rnns','project','sakana-plastic-rnns','PAIRED ABLATION STAGE',null],
    [369,'arxiv:2610.07907','paper','sakana-continuous-memory-machines','ANCHORED SCALE BENCH','github:sakanaai/continuous-memory-machines']
  ];
  const previousOriginals=new Set(manifest.assets.slice(0,367).map(asset=>asset.delivery?.sourceSha256));
  const newOriginals=new Set();
  for(const [index,id,kind,slug,label,alternateKey] of commissioned){
    const source=catalog.sources.find(item=>item.id===id);
    assert.ok(source,`Missing catalog source: ${id}`);
    assert.equal(source.kind,kind);
    if(alternateKey) assert.ok(source.keys.includes(alternateKey),`Missing alternate key ${alternateKey} on ${id}`);
    const record=manifest.assets.find(asset=>asset.sourceId===id);
    assert.ok(record,`Missing commissioned artwork: ${id}`);
    assert.equal(record.index,index);
    assert.equal(record.output,`media/cards/card-${index}-${slug}.webp`);
    assert.equal(record.label,label);
    assert.deepEqual(record.dimensions,[960,640]);
    assert.deepEqual(record.delivery.sourceDimensions,[1264,848]);
    assert.match(record.delivery.sourceSha256,/^[0-9a-f]{64}$/);
    assert.ok(!previousOriginals.has(record.delivery.sourceSha256),`Reused original: ${id}`);
    newOriginals.add(record.delivery.sourceSha256);
    assert.ok(record.generationReferenceUrls.includes(source.url));
    const expected=new URL(`../${record.output}`,import.meta.url).href;
    assert.equal(sourceArtwork(source).src,expected);
    assert.equal(sourceArtwork(source).label,label);
    for(const detail of [false,true]){
      const html=artworkCover(source,{detail});
      assert.ok(!html.includes('is-art-fallback'));
      assert.ok(html.includes('<img data-source-artwork'));
      assert.ok(html.includes(`src="${expected}"`));
    }
  }
  assert.equal(newOriginals.size,commissioned.length);
});


test('the Agentic Vault v0.67.0 security and context-rot covers retain dedicated artwork and provenance',()=>{
  const commissioned=[
    [371,'url:https://nvd.nist.gov/vuln/detail/CVE-2026-22708','article','cve-2026-22708-env-allowlist','SEALED ENVIRONMENT VALVE'],
    [372,'url:https://nvd.nist.gov/vuln/detail/CVE-2026-55607','article','cve-2026-55607-worktree-escape','ARRESTED WORKTREE SPUR'],
    [373,'url:https://nvd.nist.gov/vuln/detail/CVE-2026-39861','article','cve-2026-39861-symlink-escape','SEVERED LINK CONDUIT'],
    [374,'url:https://nvd.nist.gov/vuln/detail/CVE-2026-50549','article','cve-2026-50549-canonical-fallback','FAIL-CLOSED PATH GAUGE'],
    [375,'url:https://nvd.nist.gov/vuln/detail/CVE-2026-63093','article','cve-2026-63093-binary-planting','SHADOWED TOOL PLINTH'],
    [376,'url:https://nvd.nist.gov/vuln/detail/CVE-2026-30615','article','cve-2026-30615-windsurf-mcp','PINNED CONFIG CASSETTE'],
    [377,'url:https://nvd.nist.gov/vuln/detail/CVE-2026-42856','article','cve-2026-42856-wildcard-mcp','CLOSED WILDCARD APERTURE'],
    [378,'url:https://nvd.nist.gov/vuln/detail/CVE-2026-34742','article','cve-2026-34742-localhost-rebinding','LOOPBACK ORIGIN BAFFLE'],
    [379,'url:https://nvd.nist.gov/vuln/detail/CVE-2026-75130','article','cve-2026-75130-custom-instructions','COMPANION RULE LOUPE'],
    [380,'url:https://nvd.nist.gov/vuln/detail/CVE-2026-86063','article','cve-2026-86063-plugin-pin','VERIFIED HEAD PIN'],
    [381,'arxiv:2606.09090','paper','arxiv-2606-09090-context-rot','STALE SCRIPT DRIFT'],
    [382,'arxiv:2607.17937','paper','arxiv-2607-17937-skill-rot','TRAJECTORY CHECK DECAY']
  ];
  const previousOriginals=new Set(manifest.assets.slice(0,370).map(asset=>asset.delivery?.sourceSha256));
  const newOriginals=new Set();
  for(const [index,id,kind,slug,label] of commissioned){
    const source=catalog.sources.find(item=>item.id===id);
    assert.ok(source,`Missing catalog source: ${id}`);
    assert.equal(source.kind,kind);
    const record=manifest.assets.find(asset=>asset.sourceId===id);
    assert.ok(record,`Missing commissioned artwork: ${id}`);
    assert.equal(record.index,index);
    assert.equal(record.output,`media/cards/card-${index}-${slug}.webp`);
    assert.equal(record.label,label);
    assert.deepEqual(record.dimensions,[960,640]);
    assert.deepEqual(record.delivery.sourceDimensions,[1264,848]);
    assert.match(record.delivery.sourceSha256,/^[0-9a-f]{64}$/);
    assert.ok(!previousOriginals.has(record.delivery.sourceSha256),`Reused original: ${id}`);
    newOriginals.add(record.delivery.sourceSha256);
    assert.ok(record.generationReferenceUrls.includes(source.url));
    const expected=new URL(`../${record.output}`,import.meta.url).href;
    assert.equal(sourceArtwork(source).src,expected);
    assert.equal(sourceArtwork(source).label,label);
    for(const detail of [false,true]){
      const html=artworkCover(source,{detail});
      assert.ok(!html.includes('is-art-fallback'));
      assert.ok(html.includes('<img data-source-artwork'));
      assert.ok(html.includes(`src="${expected}"`));
    }
  }
  assert.equal(newOriginals.size,commissioned.length);
});

test('the Semantic Crosscheck v0.42.0 deployed-lineage and temporal-coverage covers retain dedicated artwork and provenance',()=>{
  const commissioned=[
    [383,'url:https://www.rfc-editor.org/rfc/rfc3339','format','rfc3339','OFFSET MINUTE LIMIT'],
    [384,'github:dateutil/dateutil','project','dateutil','OFFSET PARSER GAUGE'],
    [385,'doi:10.1007/s11334-015-0266-2','paper','interaction-coverage','THREE FACTOR CORNERS'],
    [386,'doi:10.6028/nist.ir.7878','paper','nistir7878','UNOBSERVED CONFIGURATION'],
    [387,'github:stripe/pg-schema-diff','project','pg-schema-diff','VIEW RELATION EDGES'],
    [388,'doi:10.14778/3311880.3311882','paper','temporal-multisets','SNAPSHOT MULTIPLICITY']
  ];
  const previousOriginals=new Set(manifest.assets.slice(0,382).map(asset=>asset.delivery?.sourceSha256));
  const newOriginals=new Set();
  for(const [index,id,kind,slug,label] of commissioned){
    const source=catalog.sources.find(item=>item.id===id);
    assert.ok(source,`Missing catalog source: ${id}`);
    assert.equal(source.kind,kind);
    const record=manifest.assets.find(asset=>asset.sourceId===id);
    assert.ok(record,`Missing commissioned artwork: ${id}`);
    assert.equal(record.index,index);
    assert.equal(record.output,`media/cards/card-${index}-${slug}.webp`);
    assert.equal(record.label,label);
    assert.deepEqual(record.dimensions,[960,640]);
    assert.deepEqual(record.delivery.sourceDimensions,[1536,1024]);
    assert.match(record.delivery.sourceSha256,/^[0-9a-f]{64}$/);
    assert.ok(!previousOriginals.has(record.delivery.sourceSha256),`Reused original: ${id}`);
    newOriginals.add(record.delivery.sourceSha256);
    assert.ok(record.generationReferenceUrls.includes(source.url));
    const expected=new URL(`../${record.output}`,import.meta.url).href;
    assert.equal(sourceArtwork(source).src,expected);
    assert.equal(sourceArtwork(source).label,label);
    for(const detail of [false,true]){
      const html=artworkCover(source,{detail});
      assert.ok(!html.includes('is-art-fallback'));
      assert.ok(html.includes('<img data-source-artwork'));
      assert.ok(html.includes(`src="${expected}"`));
    }
  }
  assert.equal(newOriginals.size,commissioned.length);
});

test('the Semantic Crosscheck v0.43.0 formal-math cover retains dedicated artwork and provenance',()=>{
  const commissioned=[
    [389,'github:anthropics/formal-math','project','anthropics-formal-math','CALLER OVERRIDE SEAL']
  ];
  const previousOriginals=new Set(manifest.assets.slice(0,388).map(asset=>asset.delivery?.sourceSha256));
  const newOriginals=new Set();
  for(const [index,id,kind,slug,label] of commissioned){
    const source=catalog.sources.find(item=>item.id===id);
    assert.ok(source,`Missing catalog source: ${id}`);
    assert.equal(source.kind,kind);
    const record=manifest.assets.find(asset=>asset.sourceId===id);
    assert.ok(record,`Missing commissioned artwork: ${id}`);
    assert.equal(record.index,index);
    assert.equal(record.output,`media/cards/card-${index}-${slug}.webp`);
    assert.equal(record.label,label);
    assert.deepEqual(record.dimensions,[960,640]);
    assert.deepEqual(record.delivery.sourceDimensions,[1264,848]);
    assert.match(record.delivery.sourceSha256,/^[0-9a-f]{64}$/);
    assert.ok(!previousOriginals.has(record.delivery.sourceSha256),`Reused original: ${id}`);
    newOriginals.add(record.delivery.sourceSha256);
    assert.ok(record.generationReferenceUrls.includes(source.url));
    const expected=new URL(`../${record.output}`,import.meta.url).href;
    assert.equal(sourceArtwork(source).src,expected);
    assert.equal(sourceArtwork(source).label,label);
    for(const detail of [false,true]){
      const html=artworkCover(source,{detail});
      assert.ok(!html.includes('is-art-fallback'));
      assert.ok(html.includes('<img data-source-artwork'));
      assert.ok(html.includes(`src="${expected}"`));
    }
  }
  assert.equal(newOriginals.size,commissioned.length);
});

test('the Node PG Defense v0.11.0 PQC covers retain dedicated artwork and provenance',()=>{
  const commissioned=[
    [390,'url:https://csrc.nist.gov/publications/detail/fips/203/final','format','fips-203-mlkem','LATTICE CAPSULE KEY'],
    [391,'url:https://csrc.nist.gov/publications/detail/fips/204/final','format','fips-204-mldsa','LATTICE SIGNET SEAL'],
    [392,'url:https://csrc.nist.gov/publications/detail/fips/205/final','format','fips-205-slhdsa','STATELESS HASH TREE'],
    [393,'url:https://csrc.nist.gov/publications/detail/sp/800-227/final','format','sp-800-227-kem','HYBRID KEM COMBINER'],
    [394,'url:https://csrc.nist.gov/publications/detail/sp/800-38d/final','format','sp-800-38d-gcm','GALOIS COUNTER TAG'],
    [395,'url:https://nvlpubs.nist.gov/nistpubs/ir/2026/NIST.IR.8547.pdf','article','nist-ir-8547','TRANSITION HORIZON'],
    [396,'url:https://eprint.iacr.org/2024/039','paper','xwing-hybrid-kem','DUAL-WING ENCAPSULATION'],
    [397,'url:https://eprint.iacr.org/2022/268','paper','ctx-committing-aead','COMMITTED TAG BINDING'],
    [398,'url:https://eprint.iacr.org/2020/1456','paper','aead-key-commitment','MULTI-KEY COLLISION TRAP'],
    [399,'github:usnistgov/acvp-server','project','nist-acvp-server','VECTOR BENCHMARK SUITE'],
    [400,'github:c2sp/wycheproof','project','c2sp-wycheproof','EDGE-CASE PROBE DECK'],
    [401,'github:c2sp/cctv','project','c2sp-cctv','EXPANDED KEY FOUNDRY'],
    [402,'github:pq-code-package/mlkem-native','project','mlkem-native','NATIVE KEM CROSSCHECK'],
    [403,'github:pq-code-package/mldsa-native','project','mldsa-native','NATIVE DSA CROSSCHECK'],
    [404,'url:https://www.rfc-editor.org/info/rfc9180','format','rfc9180-hpke','HYBRID ENVELOPE CIPHER'],
    [405,'url:https://datatracker.ietf.org/doc/draft-ietf-hpke-pq','article','draft-hpke-pq','POST-QUANTUM HPKE SUITE'],
    [406,'url:https://www.rfc-editor.org/info/rfc9266','format','rfc9266-tls-exporter','EXPORTER CHANNEL BINDING'],
    [407,'url:https://www.rfc-editor.org/info/rfc9881','format','rfc9881-mldsa-x509','LATTICE CERTIFICATE OID'],
    [408,'url:https://www.rfc-editor.org/info/rfc9935','format','rfc9935-mlkem-key','SEED-ONLY KEY ENCODING'],
    [409,'url:https://datatracker.ietf.org/doc/draft-ietf-uta-pqc-app','article','draft-uta-pqc-app','MTU FRAGMENTATION GAUGE'],
    [410,'url:https://openssl-library.org/news/vulnerabilities-3.5','article','openssl-35-advisories','GROUP FLATTENING AUDIT'],
    [411,'url:https://nodejs.org/en/blog/vulnerability/november-2026-security-releases','article','nodejs-2026-security','RUNTIME FLOOR MATRIX']
  ];
  const previousOriginals=new Set(manifest.assets.slice(0,389).map(asset=>asset.delivery?.sourceSha256));
  const newOriginals=new Set();
  for(const [index,id,kind,slug,label] of commissioned){
    const source=catalog.sources.find(item=>item.id===id);
    assert.ok(source,`Missing catalog source: ${id}`);
    assert.equal(source.kind,kind);
    const record=manifest.assets.find(asset=>asset.sourceId===id);
    assert.ok(record,`Missing commissioned artwork: ${id}`);
    assert.equal(record.index,index);
    assert.equal(record.output,`media/cards/card-${index}-${slug}.webp`);
    assert.equal(record.label,label);
    assert.deepEqual(record.dimensions,[960,640]);
    assert.deepEqual(record.delivery.sourceDimensions,[1264,848]);
    assert.match(record.delivery.sourceSha256,/^[0-9a-f]{64}$/);
    assert.ok(!previousOriginals.has(record.delivery.sourceSha256),`Reused original: ${id}`);
    newOriginals.add(record.delivery.sourceSha256);
    assert.ok(record.generationReferenceUrls.includes(source.url));
    const expected=new URL(`../${record.output}`,import.meta.url).href;
    assert.equal(sourceArtwork(source).src,expected);
    assert.equal(sourceArtwork(source).label,label);
    for(const detail of [false,true]){
      const html=artworkCover(source,{detail});
      assert.ok(!html.includes('is-art-fallback'));
      assert.ok(html.includes('<img data-source-artwork'));
      assert.ok(html.includes(`src="${expected}"`));
    }
  }
  assert.equal(newOriginals.size,commissioned.length);
});

test('the Semantic Crosscheck v0.44.0 BioQ and AstroQ covers retain dedicated artwork and provenance',()=>{
  const commissioned=[
    [415,'url:https://bioq.bio/docs','article','bioq-docs','FOUR-SET WIRING MATRIX'],
    [416,'url:https://astroq.ai3discovery.com/docs','article','astroq-docs','TRI-STATE ANOMALY TRIAGE']
  ];
  const previousOriginals=new Set(manifest.assets.slice(0,414).map(asset=>asset.delivery?.sourceSha256));
  const newOriginals=new Set();
  for(const [index,id,kind,slug,label] of commissioned){
    const source=catalog.sources.find(item=>item.id===id);
    assert.ok(source,`Missing catalog source: ${id}`);
    assert.equal(source.kind,kind);
    const record=manifest.assets.find(asset=>asset.sourceId===id);
    assert.ok(record,`Missing commissioned artwork: ${id}`);
    assert.equal(record.index,index);
    assert.equal(record.output,`media/cards/card-${index}-${slug}.webp`);
    assert.equal(record.label,label);
    assert.deepEqual(record.dimensions,[960,640]);
    assert.deepEqual(record.delivery.sourceDimensions,[1264,848]);
    assert.match(record.delivery.sourceSha256,/^[0-9a-f]{64}$/);
    assert.ok(!previousOriginals.has(record.delivery.sourceSha256),`Reused original: ${id}`);
    newOriginals.add(record.delivery.sourceSha256);
    assert.ok(record.generationReferenceUrls.includes(source.url));
    const expected=new URL(`../${record.output}`,import.meta.url).href;
    assert.equal(sourceArtwork(source).src,expected);
    assert.equal(sourceArtwork(source).label,label);
    for(const detail of [false,true]){
      const html=artworkCover(source,{detail});
      assert.ok(!html.includes('is-art-fallback'));
      assert.ok(html.includes('<img data-source-artwork'));
      assert.ok(html.includes(`src="${expected}"`));
    }
  }
  assert.equal(newOriginals.size,commissioned.length);
});
