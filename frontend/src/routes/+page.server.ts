import { utcDay } from '#lib/dates.svelte.ts';
import { api } from '#lib/server/api.ts';
import type { CountryCard, CountryPrayers, Photo, Story } from '#lib/types.ts';

export const load = async ({ fetch }) => {
	const [countries, news, prayers, photos] = await Promise.all([
		api<CountryCard[]>(fetch, 'countries/'),
		api<Story[]>(fetch, 'news/'),
		api<CountryPrayers[]>(fetch, 'prayers/'),
		api<Photo[]>(fetch, 'home-photos/')
	]);
	const day = utcDay();
	// A different photo opens the page each day.
	const first = day % photos.length || 0;
	return {
		photos: [...photos.slice(first), ...photos.slice(0, first)],
		countries,
		news: news.slice(0, 3),
		prayers,
		day
	};
};
