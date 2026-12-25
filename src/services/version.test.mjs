import test from 'node:test';
import assert from 'node:assert/strict';
import { VersionService } from './version.mjs';

const baseURL = 'https://example.org/atlas/?view=atlas';
const reply = buildId => ({ ok: true, json: async () => ({ buildId }) });

function service(replies, options = {}) {
  const opened = [], changes = [], calls = [];
  const sut = new VersionService({
    baseURL, loadedBuild: 'A',
    fetcher(url, init) {
      assert.equal(this, globalThis);
      calls.push({ url: new URL(url), init });
      const next = replies[Math.min(calls.length, replies.length) - 1];
      return next instanceof Error ? Promise.reject(next) : Promise.resolve(next);
    },
    go: (url, replace) => opened.push({ url: new URL(url), replace }),
    onChange: pending => changes.push(pending), ...options,
  });
  return { sut, opened, changes, calls };
}

test('a check reports what it found and never moves the page by itself', async () => {
  const { sut, opened, changes, calls } = service([reply('A'), reply('B'), new Error('offline')]);
  assert.equal(await sut.check(), 'current');
  assert.equal(await sut.check(), 'pending');
  assert.equal(await sut.check(), 'unavailable');
  assert.equal(sut.pending, 'B', 'a failed check does not forget a build already seen');
  assert.deepEqual(changes, [null, 'B']);
  assert.deepEqual(opened, []);
  assert.equal(calls[0].init.cache, 'no-store');
  assert.equal(calls[0].url.pathname, '/atlas/version.json');
});

test('leaving is decided at once from what is already known', async () => {
  const { sut, opened, calls } = service([reply('B')]);
  assert.equal(sut.leave('?view=sources'), false);
  assert.equal(calls.length, 0);
  await sut.check();
  assert.equal(sut.leave('?view=sources&q=memory', { replace: true }), true);
  assert.equal(opened[0].url.search, '?view=sources&q=memory&_build=B');
  assert.equal(opened[0].replace, true);
});

test('a rollback is a different build too, and returning to the running one clears the notice', async () => {
  const { sut } = service([reply('B'), reply('A')]);
  await sut.check();
  await sut.check();
  assert.equal(sut.pending, null);
  assert.equal(sut.leave('?view=sources'), false);
});

test('a stale copy that came back for the new address does not reload on every move', async () => {
  const { sut, opened } = service([reply('B')], { baseURL: 'https://example.org/atlas/?_build=B' });
  await sut.check();
  assert.equal(sut.leave('?view=sources'), false);
  assert.equal(sut.leave('?view=sources', { force: true }), true);
  assert.equal(opened.length, 1);
});

test('odd answers are ignored and checks do not pile up', async () => {
  for (const odd of ['', 7, '<script>', 'x'.repeat(200)]) {
    const { sut } = service([reply(odd)]);
    assert.equal(await sut.check(), 'unavailable');
    assert.equal(sut.pending, null);
  }
  const { sut, calls } = service([reply('A')]);
  await Promise.all([sut.check(), sut.check()]);
  assert.equal(calls.length, 1);
  assert.equal(await service([reply('B')], { loadedBuild: '__BUILD_ID__' }).sut.check(), 'source');
});

test('checks run on return to the page, not while it is hidden, and stop when destroyed', t => {
  t.mock.timers.enable({ apis: ['setInterval'] });
  const { sut } = service([reply('A')]);
  let count = 0;
  sut.check = () => { count += 1; };
  const win = new EventTarget(), doc = Object.assign(new EventTarget(), { visibilityState: 'visible' });
  sut.attach(win, doc);
  win.dispatchEvent(new Event('focus'));
  win.dispatchEvent(new Event('pageshow'));
  doc.dispatchEvent(new Event('visibilitychange'));
  t.mock.timers.tick(60_000);
  assert.equal(count, 5);
  doc.visibilityState = 'hidden';
  doc.dispatchEvent(new Event('visibilitychange'));
  t.mock.timers.tick(60_000);
  assert.equal(count, 5);
  doc.visibilityState = 'visible';
  sut.destroy();
  win.dispatchEvent(new Event('focus'));
  t.mock.timers.tick(60_000);
  assert.equal(count, 5);
});
