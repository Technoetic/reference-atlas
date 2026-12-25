import test from 'node:test';
import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';

const workflow = (await readFile(new URL('../.github/workflows/pages.yml', import.meta.url), 'utf8')).replaceAll('\r\n', '\n');
const jobs = Object.fromEntries(workflow.split('\njobs:\n')[1].split(/^ {2}(?=[a-z]+:\n)/m)
  .filter(text => /^[a-z]+:\n/.test(text))
  .map(text => [text.slice(0, text.indexOf(':')), text]));

test('nothing is published or promoted unless both test jobs pass', () => {
  assert.deepEqual(Object.keys(jobs), ['build', 'windows', 'facts', 'promote', 'deploy', 'live']);
  assert.match(jobs.promote, /^ {4}needs: \[build, windows\]$/m);
  assert.match(jobs.deploy, /^ {4}needs: \[build, windows\]$/m);
});

test('after a deployment the published site is compared with the build of the same run', () => {
  assert.match(jobs.live, /^ {4}needs: \[build, deploy\]$/m);
  assert.match(jobs.live, /BUILD: \$\{\{ needs\.build\.outputs\.build \}\}/);
  assert.match(jobs.live, /check_site\.py --build "\$BUILD"/);
  assert.match(jobs.build, /^ {6}build: \$\{\{ steps\.site\.outputs\.build \}\}$/m);
  assert.match(jobs.build, /id: site\n[^]*dist\/version\.json\)" >> "\$GITHUB_OUTPUT"/);
});

test('the Windows job tests what a Korean Windows reader has', () => {
  assert.match(jobs.windows, /runs-on: windows-latest/);
  assert.match(jobs.windows, /PYTHONUTF8: '0'/);
  assert.match(jobs.windows, /python -m unittest discover/);
});

test('both required checks exist on every run, also on the branch of the daily update', () => {
  for (const name of ['build', 'windows']) {
    // Another name, a matrix or a condition would leave main without the check that its rule asks for.
    assert.doesNotMatch(jobs[name], /^ {4}(?:if|name|strategy):/m);
  }
  assert.match(jobs.promote, /-f sha="\$GITHUB_SHA"/);
});

test('the daily update writes both results down where the rule of main looks for them', () => {
  // GitHub does not count the jobs of a dispatched run as required checks. Commit statuses count.
  const places = ['RESULTS: ${{ needs.build.result }} ${{ needs.windows.result }}', '[[ "$RESULTS" == "success success" ]]', 'jq -e',
    'for check in build windows; do', '"$repo/statuses/$GITHUB_SHA" -f state=success -f context="$check"', '--method PATCH'].map(text => jobs.promote.indexOf(text));
  assert.ok(places.every((at, index) => at > (places[index - 1] ?? 0)), `in this order: ${places}`);
});

test('one job runs the oldest Python that the README promises', async () => {
  const readme = await readFile(new URL('../README.md', import.meta.url), 'utf8');
  const oldest = readme.match(/Python (3\.\d+) or later/)[1];
  assert.match(jobs.windows, new RegExp(`python-version: '${oldest.replace('.', '\\.')}'`));
});

test('somebody tells when a pinned action gets old', async () => {
  const wanted = await readFile(new URL('../.github/dependabot.yml', import.meta.url), 'utf8');
  assert.match(wanted, /package-ecosystem: github-actions[^]*interval: monthly[^]*groups:/);
  for (const [line] of workflow.matchAll(/\buses: .*/g)) assert.match(line, /@[a-f0-9]{40} # v\d+\.\d+\.\d+$/);
});

test('actions are pinned to commits and only two jobs may write', () => {
  const actions = [...workflow.matchAll(/\buses: (\S+)/g)].map(match => match[1]);
  assert.ok(actions.length >= 6);
  for (const action of actions) assert.match(action, /@[a-f0-9]{40}$/);
  assert.match(workflow, /^permissions:\n {2}contents: read$/m);
  const writes = Object.fromEntries(Object.entries(jobs).map(([name, text]) => [name, [...text.matchAll(/^ *([\w-]+): *write\b/gm)].map(match => match[1]).sort()]));
  assert.deepEqual(writes, { build: [], windows: [], facts: [], promote: ['actions', 'contents', 'statuses'], deploy: ['id-token', 'pages'], live: [] });
  assert.doesNotMatch(workflow, /write-all/);
});

test('a refresh branch may change only generated data', () => {
  const allowed = jobs.promote.match(/IN\(([^)]*)\)/)[1].match(/[\w./-]+/g);
  assert.deepEqual(allowed.sort(), [
    'data/catalog.csv', 'data/catalog.json', 'data/registry.source.json', 'src/core/release-index.mjs',
  ]);
});

test('the release lookup can fail without stopping the daily deployment', () => {
  assert.match(workflow, /schedule:\n(?: {4}#.*\n)* {4}- cron: '\d+ \d+ \* \* \*'/);
  const step = jobs.build.split('- name: ').find(text => text.includes('release_status.py'));
  assert.match(step, /continue-on-error: true/);
  assert.match(jobs.build, /STATUS_FILE: \$\{\{ runner\.temp \}\}\/status\.json/);
});
