import { api } from '#lib/server/api.ts';
import type { CountryCard, CountryPrayers, Photo, Story } from '#lib/types.ts';

const DAY = 24 * 60 * 60 * 1000;

export const load = async ({ fetch }) => {
	const [countries, news, prayers, photos] = await Promise.all([
		api<CountryCard[]>(fetch, 'countries/'),
		api<Story[]>(fetch, 'news/'),
		api<CountryPrayers[]>(fetch, 'prayers/'),
		api<Photo[]>(fetch, 'home-photos/')
	]);
	// A different photo opens the page each day.
	const first = Math.floor(Date.now() / DAY) % photos.length || 0;
	return {
		photos: [...photos.slice(first), ...photos.slice(0, first)],
		countries,
		news: news.slice(0, 3),
		// The countries take turns, a week each.
		pray: prayers.at(Math.floor(Date.now() / (7 * DAY)) % prayers.length),
		weekday: new Date().getUTCDay()
	};
};
