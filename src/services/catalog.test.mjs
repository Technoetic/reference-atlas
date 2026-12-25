import test from 'node:test';
import assert from 'node:assert/strict';
import { CatalogService } from './catalog.mjs';

const catalog = { schemaVersion: 1, sources: [], snapshots: {} };
const answer = (status, body = catalog) => ({ ok: status === 200, status, json: async () => body });

function service(replies, options = {}) {
  const urls = [];
  function fetcher(url, init) {
    // Browsers refuse a fetch that was detached from the window.
    assert.equal(this, globalThis);
    urls.push(new URL(url));
    const reply = replies[Math.min(urls.length, replies.length) - 1];
    return typeof reply === 'function' ? reply(init) : Promise.resolve(reply);
  }
  return { urls, service: new CatalogService({ baseURL: 'https://example.org/atlas/?view=sources', dataId: 'abc123', retryMs: 1, fetcher, ...options }) };
}

test('a built page reads the light index first and the full catalog only once', async () => {
  const { urls, service: sut } = service([answer(200)]);
  await sut.load();
  await Promise.all([sut.details(), sut.details()]);
  assert.deepEqual(urls.map(url => url.pathname + url.search), ['/atlas/data/index.json?v=abc123', '/atlas/data/catalog.json?v=abc123']);
});

test('an unbuilt checkout reads the catalog it has', async () => {
  const { urls, service: sut } = service([answer(200)], { dataId: '__DATA_ID__' });
  await sut.load();
  assert.deepEqual(urls.map(url => url.pathname + url.search), ['/atlas/data/catalog.json']);
});

test('one hiccup is retried unseen; a missing file is not', async () => {
  const hiccup = service([answer(503), answer(200)]);
  await hiccup.service.load();
  assert.equal(hiccup.urls.length, 2);
  const missing = service([answer(404)]);
  await assert.rejects(missing.service.load(), /HTTP 404/);
  assert.equal(missing.urls.length, 1);
});

test('failures are told in Korean, and quotations can be asked for again', async () => {
  const offline = () => Promise.reject(new TypeError('Failed to fetch'));
  const { service: sut } = service([offline, offline, answer(200)]);
  await assert.rejects(sut.details(), /인터넷 연결을 확인해 주세요/);
  await sut.details();
  const broken = service([{ ok: true, status: 200, json: async () => JSON.parse('{"a"') }]);
  await assert.rejects(broken.service.load(), /온전하지 않습니다/);
  const wrong = service([answer(200, { schemaVersion: 9 })]);
  await assert.rejects(wrong.service.load());
});

test('a silent server is given up on', async () => {
  const silent = ({ signal }) => new Promise((_, reject) => signal.addEventListener('abort', () => reject(signal.reason)));
  // Abort timers do not keep Node running on their own.
  const alive = setInterval(() => {}, 5);
  try {
    await assert.rejects(service([silent], { timeoutMs: 5 }).service.load(), /늦어지고 있습니다/);
  } finally { clearInterval(alive); }
});

test('the last check time is optional', async () => {
  const status = { repositories: [] };
  assert.equal(await service([answer(200, status)]).service.status(), status);
  assert.equal(await service([answer(404)]).service.status(), null);
});
