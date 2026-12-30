import { error } from '@sveltejs/kit';
import { MEASURES } from '#lib/measures.ts';
import { chartFrom } from '#lib/server/chart.ts';
import { csv } from '#lib/server/csv.ts';

export const GET = async ({ fetch, url }) => {
	const { chart } = await chartFrom(fetch, url);
	// Pew Research Center and Open Doors don't let us hand their tables on.
	if (!MEASURES[chart.measure].open) error(404);
	const [source] = chart.sources;
	const credit = `${source.publisher}, ${source.title}, ${source.url}`;
	return csv(chart.measure.replaceAll('_', '-'), [
		['place', 'year', 'value', 'source'],
		...chart.series.flatMap(({ name, points }) =>
			points.map(({ year, value }) => [name || 'World', year, value ?? '', credit])
		)
	]);
};
