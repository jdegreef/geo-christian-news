import { api } from '#lib/server/api.ts';
import type { Country, CountryCard } from '#lib/types.ts';

export const load = async ({ fetch, params }) => {
	const [country, countries] = await Promise.all([
		api<Country>(fetch, `countries/${encodeURIComponent(params.slug)}/`),
		api<CountryCard[]>(fetch, 'countries/')
	]);
	return { country, countries, weekday: new Date().getUTCDay() };
};
