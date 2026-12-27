import { utcDay } from '#lib/dates.svelte.ts';
import { api } from '#lib/server/api.ts';
import type { CountryCard, DayPrayer, GuideCard, Photo, Story, TopicCard } from '#lib/types.ts';

/** How many countries the page shows. The map above them opens all the rest. */
const SHOWN = 6;

export const load = async ({ fetch }) => {
	const day = utcDay();
	const [countries, news, prayers, photos, guides, topics] = await Promise.all([
		api<CountryCard[]>(fetch, 'countries/'),
		api<Story[]>(fetch, 'news/'),
		// Yesterday, today and tomorrow: the reader's day may not be the server's.
		api<DayPrayer[]>(fetch, 'prayers/days/', { from: String(day - 1), count: '3' }),
		api<Photo[]>(fetch, 'home-photos/'),
		api<GuideCard[]>(fetch, 'guides/'),
		api<TopicCard[]>(fetch, 'topics/')
	]);
	// A different photo opens the page each day.
	const first = day % photos.length || 0;
	// So do different countries, and every country has its turn within a few days.
	const from = (day * SHOWN) % countries.length || 0;
	return {
		photos: [...photos.slice(first), ...photos.slice(0, first)],
		countries,
		shown: [...countries.slice(from), ...countries.slice(0, from)].slice(0, SHOWN),
		news: news.slice(0, 3),
		start: guides.find((g) => g.kind === 'start'),
		questions: guides.filter((g) => g.kind === 'question').slice(0, 4),
		prayers,
		topics: topics.map(({ slug, name }) => ({ slug, name })),
		day
	};
};
