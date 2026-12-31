import { m } from '#lib/paraglide/messages.js';
import { localizeHref } from '#lib/paraglide/runtime.js';
import { SITE_URL } from '#lib/site.ts';

/** Tall enough for each chart on a phone. */
const HEIGHTS: Record<string, number> = {
	countries: 1320,
	home: 1000,
	regions: 930,
	country: 690,
	pentecostal: 650,
	age: 650,
	chart: 760,
	pressure: 760
};
export const embedHeight = (chart: string) => HEIGHTS[chart] ?? 860;

/** The code that puts a chart on someone else's site. `path` is its page under /embed. */
export function embedCode(chart: string, path: string, title: string) {
	const name = `${title}, ${m.site_name()}`.replaceAll('&', '&amp;').replaceAll('"', '&quot;');
	return `<iframe src="${SITE_URL}${localizeHref(path).replaceAll('&', '&amp;')}" title="${name}" width="100%" height="${embedHeight(chart)}" style="border:0;max-width:40rem" loading="lazy"></iframe>`;
}
