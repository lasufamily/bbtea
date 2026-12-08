import servings from '../data/starbucks-servings.json';
import type { Drink } from './types';

type Serving = { sizes: string[]; labels: Record<string, string>; shortCalories: string | null };
export const starbucksServing = (drink: Pick<Drink, 'slug'>): Serving =>
  servings[drink.slug as keyof typeof servings];

export function starbucksCalories(drink: Drink, label: string): string | undefined {
  const serving = starbucksServing(drink);
  const size = serving.sizes.find(size => serving.labels[size] === label);
  return size === 'Q' ? serving.shortCalories ?? undefined
    : size === 'S' ? drink.caloriesSmall
    : size === 'M' ? drink.caloriesM
    : size === 'L' ? drink.caloriesL : undefined;
}

export function starbucksCalorieLabels(drinks: Drink[]): string[] {
  return ['Short', 'Tall', 'Grande', 'Venti', 'Solo', 'Doppio'].filter(label =>
    drinks.some(drink => Object.values(starbucksServing(drink).labels).includes(label)));
}
