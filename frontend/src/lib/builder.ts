import { localizeHref } from '#lib/paraglide/runtime.js';

/** The most countries on one chart. More lines than this can't be told apart. */
export const MOST = 5;

/** What a reader chose in the chart builder. */
export interface Choice {
	measure: string;
	places: string[];
	/** Show the whole world too. */
	world: boolean;
	view: 'now' | 'time';
}

export function choiceParams({ measure, places, world, view }: Choice) {
	const params = new URLSearchParams({ m: measure });
	for (const slug of places) params.append('c', slug);
	if (world) params.set('world', '1');
	if (view === 'time') params.set('view', view);
	return params;
}

/** The address of a chart in the builder, or of its page for other websites. */
export const chartHref = (choice: Choice, path = '/chart-builder') =>
	`${localizeHref(path)}?${choiceParams(choice)}`;
