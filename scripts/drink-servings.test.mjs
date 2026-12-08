import test from 'node:test';
import assert from 'node:assert/strict';
import * as servings from '../src/lib/drinkServings.ts';
import { readFile } from 'node:fs/promises';

const drink = (slug, values = {}) => ({
  id: slug, slug, name: slug, brands: [{ slug: 'kenangan-coffee' }],
  healthierChoice: false, published: true, ...values,
});

test('small Kenangan cups become sizes of the existing drink without changing its other values', () => {
  assert.equal(typeof servings.combineKenanganSizes, 'function');
  const regular = drink('kenangan-coffee-avocado-coffee', { name: 'Avocado Coffee', caloriesM: '341', caloriesL: '426', caloriesPer100ml: '72' });
  const small = drink('kenangan-coffee-small-avocado-coffee', { priceM: 6.5, caloriesM: '256' });
  const result = servings.combineKenanganSizes([small, regular]);
  assert.equal(result.length, 1);
  assert.equal(result[0].name, 'Avocado Coffee');
  assert.equal(result[0].priceSmall, 6.5);
  assert.equal(result[0].smallServingLabel, 'Small iced');
  assert.equal(result[0].caloriesSmall, '256');
  assert.equal(result[0].caloriesM, '341');
  assert.equal(result[0].caloriesL, '426');
  assert.equal(result[0].priceM, undefined);
  assert.equal(result[0].priceL, undefined);
  assert.equal(regular.priceSmall, undefined, 'Source data must not be mutated');
});

test('merging sizes keeps hot and iced recipes separate and preserves zero or missing values', () => {
  assert.equal(typeof servings.combineKenanganSizes, 'function');
  const result = servings.combineKenanganSizes([
    drink('kenangan-coffee-hot-latte'),
    drink('kenangan-coffee-iced-latte'),
    drink('kenangan-coffee-small-hot-latte', { name: 'Small Hot Latte', priceM: 0, caloriesM: '0' }),
    drink('kenangan-coffee-small-iced-latte', { name: 'Small Iced Latte' }),
  ]);
  assert.equal(result.length, 2);
  assert.equal(result[0].smallServingLabel, 'Small hot');
  assert.equal(result[0].priceSmall, 0);
  assert.equal(result[0].caloriesSmall, '0');
  assert.equal(result[1].smallServingLabel, 'Small iced');
  assert.equal(result[1].priceSmall, undefined);
});

test('unpaired small cups and other brands are retained', () => {
  assert.equal(typeof servings.combineKenanganSizes, 'function');
  const input = [drink('kenangan-coffee-small-orphan'), drink('small-latte', { brands: [{ slug: 'other' }] })];
  assert.deepEqual(servings.combineKenanganSizes(input), input);
});

test('small-cup static redirects precede wildcard rules in the deployment file', async () => {
  const redirects = await readFile(new URL('../public/_redirects', import.meta.url), 'utf8');
  const lines = redirects.split('\n').filter(line => line.trim() && !line.startsWith('#'));
  const firstDynamic = lines.findIndex(line => line.split(/\s+/)[0].includes('*'));
  for (const [index, line] of lines.entries()) {
    if (line.startsWith('/drinks/kenangan-coffee-small-')) {
      assert.ok(index < firstDynamic, `Static size redirect follows a wildcard rule: ${line}`);
    }
  }
});

test('R&B serving rows retain sold sizes with missing prices and keep XL separate from large', () => {
  assert.equal(typeof servings.menuServingPrices, 'function');
  const rows = servings.menuServingPrices({ priceM: 0, priceL: undefined, priceOneLitre: 6.9 }, {
    sizes: ['M', 'L', '1L'], labels: { M: 'Regular', L: 'Large', '1L': 'XL (1 litre)' },
  });
  assert.deepEqual(rows, [
    { label: 'Regular', value: 0 }, { label: 'Large', value: undefined }, { label: 'XL (1 litre)', value: 6.9 },
  ]);
});

test('single hot and unlabelled servings do not invent other cup sizes', () => {
  assert.equal(typeof servings.menuServingPrices, 'function');
  const values = { priceM: 5.6, priceL: 6.6 };
  assert.deepEqual(servings.menuServingPrices(values, { sizes: ['M'], labels: { M: 'Hot' } }), [{ label: 'Hot', value: 5.6 }]);
  assert.deepEqual(servings.menuServingPrices(values, { sizes: ['M'], labels: { M: 'Serving' } }), [{ label: 'Serving', value: 5.6 }]);
});

test('small, regular and large prices remain distinct, including missing small and zero regular', () => {
  assert.deepEqual(servings.menuServingPrices({ priceSmall: 4, priceM: 0 }, {
    sizes: ['S', 'M', 'L'], labels: { S: 'Small hot', M: 'Regular hot', L: 'Large hot' },
  }), [
    { label: 'Small hot', value: 4 }, { label: 'Regular hot', value: 0 }, { label: 'Large hot', value: undefined },
  ]);
  assert.deepEqual(servings.menuServingPrices({}, {
    sizes: ['S', 'M'], labels: { S: 'Single', M: 'Double' },
  }), [{ label: 'Single', value: undefined }, { label: 'Double', value: undefined }]);
});
