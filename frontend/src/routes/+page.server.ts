import { utcDay } from '#lib/dates.svelte.ts';
import { api } from '#lib/server/api.ts';
import type { CountryCard, DayPrayer, Photo, Story, TopicCard } from '#lib/types.ts';

export const load = async ({ fetch }) => {
	const day = utcDay();
	const [countries, news, prayers, photos, topics] = await Promise.all([
		api<CountryCard[]>(fetch, 'countries/'),
		api<Story[]>(fetch, 'news/'),
		// Yesterday, today and tomorrow: the reader's day may not be the server's.
		api<DayPrayer[]>(fetch, 'prayers/days/', { from: String(day - 1), count: '3' }),
		api<Photo[]>(fetch, 'home-photos/'),
		api<TopicCard[]>(fetch, 'topics/')
	]);
	// A different photo opens the page each day.
	const first = day % photos.length || 0;
	return {
		photos: [...photos.slice(first), ...photos.slice(0, first)],
		countries,
		news: news.slice(0, 3),
		prayers,
		topics: topics.map(({ slug, name }) => ({ slug, name })),
		day
	};
};
