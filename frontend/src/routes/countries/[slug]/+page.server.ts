import { utcDay } from '#lib/dates.svelte.ts';
import { api } from '#lib/server/api.ts';
import { whereNext } from '#lib/server/next.ts';
import type { Country, CountryCard } from '#lib/types.ts';

export const load = async ({ fetch, params }) => {
	const [country, countries, follow] = await Promise.all([
		api<Country>(fetch, `countries/${encodeURIComponent(params.slug)}/`),
		api<CountryCard[]>(fetch, 'countries/'),
		api<{ open: boolean }>(fetch, 'follow/')
	]);
	return {
		languages: country.languages,
		country,
		countries,
		where: whereNext(country.slug, countries),
		day: utcDay(),
		follow: follow.open
	};
};
