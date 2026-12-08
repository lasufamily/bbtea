import type { Drink } from './types.ts';

/** Small cups share a product page with the same preparation's larger cups. */
export function combineKenanganSizes(drinks: Drink[]): Drink[] {
  const isKenangan = (drink: Drink) => drink.brands.some(brand => brand.slug === 'kenangan-coffee');
  const bySlug = new Map(drinks.map(drink => [drink.slug, drink]));
  const merged = new Map<string, Drink>();
  const smallSlugs = new Set<string>();

  for (const small of drinks) {
    if (!isKenangan(small) || !small.slug.startsWith('kenangan-coffee-small-')) continue;
    const targetSlug = small.slug.replace('kenangan-coffee-small-', 'kenangan-coffee-');
    const target = bySlug.get(targetSlug);
    if (!target || !isKenangan(target)) continue;
    merged.set(targetSlug, {
      ...target,
      priceSmall: small.priceM,
      caloriesSmall: small.caloriesM,
      smallServingLabel: small.slug.startsWith('kenangan-coffee-small-hot-') ? 'Small hot' : 'Small iced',
    });
    smallSlugs.add(small.slug);
  }

  return drinks.filter(drink => !smallSlugs.has(drink.slug)).map(drink => merged.get(drink.slug) ?? drink);
}

/** Preserve each listed serving, including sold sizes whose retail price is unknown. */
export function menuServingPrices(
  drink: Pick<Drink, 'priceSmall' | 'priceM' | 'priceL' | 'priceOneLitre'>,
  serving: { sizes: string[]; labels: Record<string, string> },
): { label: string; value: number | undefined }[] {
  return serving.sizes.map(size => ({
    label: serving.labels[size] ?? size,
    value: size === 'S' ? drink.priceSmall : size === 'M' ? drink.priceM : size === 'L' ? drink.priceL : size === '1L' ? drink.priceOneLitre : undefined,
  }));
}
