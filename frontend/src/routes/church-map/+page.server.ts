import { api } from '#lib/server/api.ts';
import { chosenFrom, countriesByRegion } from '#lib/server/places.ts';
import type { DayPrayer, Story } from '#lib/types.ts';

/** The church's name and countries are in the address, so nothing about it is kept here. */
export const load = async ({ fetch, url }) => {
	const regions = await countriesByRegion(fetch);
	const chosen = chosenFrom(url, regions);
	const slugs = new Set(chosen.map(({ slug }) => slug));
	const [prayers, stories] = chosen.length
		? await Promise.all([api<DayPrayer[]>(fetch, 'prayers/days/'), api<Story[]>(fetch, 'news/')])
		: [[], []];
	return {
		regions,
		chosen,
		name: (url.searchParams.get('name') ?? '').trim().slice(0, 60),
		prayers: prayers
			.filter(({ slug }) => slugs.has(slug))
			.map(({ slug, name, title, text, has_page }) => ({ slug, name, title, text, has_page }))
			.sort((a, b) => a.name.localeCompare(b.name)),
		stories: stories
			.filter((story) => story.countries.some(({ slug }) => slugs.has(slug)))
			.slice(0, 5)
			.map(({ key, headline, date }) => ({ key, headline, date }))
	};
};
