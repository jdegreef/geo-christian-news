import { api } from '#lib/server/api.ts';
import type { CountryCard, CountryPrayers } from '#lib/types.ts';

const WEEK = 7 * 24 * 60 * 60 * 1000;

export const load = async ({ fetch }) => {
	const [countries, prayers] = await Promise.all([
		api<CountryCard[]>(fetch, 'countries/'),
		api<CountryPrayers[]>(fetch, 'prayers/')
	]);
	return {
		countries,
		// The countries take turns, a week each.
		pray: prayers.at(Math.floor(Date.now() / WEEK) % prayers.length),
		weekday: new Date().getUTCDay()
	};
};
