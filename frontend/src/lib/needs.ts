import type { Needs, YearValue } from '#lib/types.ts';

/** What the map can show. "together" counts how many of the three needs a country has. */
export const LAYERS = [
	'together',
	'poverty',
	'literacy',
	'internet_share',
	'people_per_priest'
] as const;
export type Layer = (typeof LAYERS)[number];
type Need = 'poverty' | 'literacy' | 'internet_share';

/** Where each layer's second, third and darkest shades begin. */
export const STEPS: Record<Layer, [number, number, number]> = {
	together: [1, 2, 3],
	poverty: [5, 20, 50],
	literacy: [5, 20, 40],
	internet_share: [10, 30, 60],
	people_per_priest: [5_000, 10_000, 25_000]
};

/** From this share of people on, it counts as a need. The page's note says the same. */
const COUNTS_FROM: Record<Need, number> = { poverty: 25, literacy: 25, internet_share: 50 };
export const NEEDS = Object.keys(COUNTS_FROM) as Need[];

/** The sources count people who can read and people online. We show those who can't and aren't. */
export function need(figures: Needs['places'][number]['figures'], measure: Need) {
	const found = figures[measure];
	if (!found || measure === 'poverty') return found;
	return { year: found.year, value: Math.round((100 - found.value) * 10) / 10 };
}

export interface Reading extends Partial<Pick<YearValue, 'year'>> {
	value: number;
	/** A figure is missing, so the count of needs may be higher. */
	atLeast?: boolean;
}

/** A country's value on a layer, or undefined where the figures don't say. */
export function read(
	layer: Layer,
	figures: Needs['places'][number]['figures'],
	region: YearValue | undefined
): Reading | undefined {
	if (layer === 'people_per_priest') return region;
	if (layer !== 'together') return need(figures, layer);
	const found = NEEDS.map((measure) => [measure, need(figures, measure)] as const);
	const value = found.filter(([measure, f]) => f && f.value >= COUNTS_FROM[measure]).length;
	const atLeast = found.some(([, f]) => !f);
	return value || !atLeast ? { value, atLeast } : undefined;
}

/** The shade for a value, from 1 to 4. */
export const step = (layer: Layer, value: number) =>
	1 + STEPS[layer].filter((from) => value >= from).length;
