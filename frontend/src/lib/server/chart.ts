import { MOST, type Choice } from '#lib/builder.ts';
import { MEASURES } from '#lib/measures.ts';
import { api } from '#lib/server/api.ts';
import type { ChartData } from '#lib/types.ts';

/** Shown to someone who has chosen nothing yet. */
const FIRST: Choice = {
	measure: 'christian_share',
	places: ['nigeria', 'brazil', 'united-states', 'south-korea'],
	world: true,
	view: 'time'
};

/** The chart an address asks for, and its figures. */
export async function chartFrom(fetch: typeof globalThis.fetch, url: URL) {
	const asked = url.searchParams;
	const measure = asked.get('m') ?? '';
	const choice: Choice = asked.size
		? {
				measure: measure in MEASURES ? measure : FIRST.measure,
				places: [...new Set(asked.getAll('c'))].slice(0, MOST),
				world: asked.has('world'),
				view: asked.get('view') === 'time' ? 'time' : 'now'
			}
		: FIRST;
	const chart = await api<ChartData>(fetch, 'chart/', {
		measure: choice.measure,
		places: [...choice.places, ...(choice.world ? ['world'] : [])].join(',')
	});
	return { choice, chart };
}
