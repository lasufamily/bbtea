import test from 'node:test';
import assert from 'node:assert/strict';

const load = () => import('../src/lib/menuPhotos.ts');
const photo = (id, year, extra = {}) => ({
  id, year, url: `https://images.bbtea.sg/menus/test/${id}.webp`,
  previewUrl: `https://images.bbtea.sg/menus/test/${id}-preview.webp`,
  width: 2400, height: 3200, previewWidth: 1200, previewHeight: 1600,
  alt: 'Test brand menu board', sha256: id.repeat(64).slice(0, 64),
  fullSha256: 'd'.repeat(64), previewSha256: 'e'.repeat(64), ...extra,
});

test('menu photo groups preserve capture years and image order across later additions', async () => {
  const { groupMenuPhotos } = await load();
  const older = photo('a', 2025, { takenOn: '2025-12-30' });
  const newer = photo('b', 2026, { takenOn: '2026-12-08' });
  const second = photo('c', 2026);
  assert.deepEqual(groupMenuPhotos([older, newer, second]).map(g => [g.year, g.photos.map(p => p.id)]), [
    [2026, ['b', 'c']], [2025, ['a']],
  ]);
  assert.deepEqual(groupMenuPhotos([]), []);
});

test('repeated imports cannot display a duplicate image twice', async () => {
  const { groupMenuPhotos } = await load();
  const original = photo('a', 2026);
  const duplicate = { ...original, id: 'different-id' };
  assert.equal(groupMenuPhotos([original, duplicate])[0].photos.length, 1);
});

test('invalid photo metadata fails before misleading dates or inaccessible images publish', async () => {
  const { groupMenuPhotos } = await load();
  for (const extra of [
    { takenOn: '2025-12-30' }, { takenOn: '2026-02-30' }, { alt: '' },
    { width: 0 }, { url: 'https://example.com/menu.webp' }, { year: 0 }, { fullSha256: 'invalid' },
  ]) assert.throws(() => groupMenuPhotos([photo('a', 2026, extra)]));
});
