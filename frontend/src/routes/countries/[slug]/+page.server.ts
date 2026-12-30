import { utcDay } from '#lib/dates.svelte.ts';
import { api } from '#lib/server/api.ts';
import { whereNext } from '#lib/server/next.ts';
import type { Country, CountryCard, CountryCharts } from '#lib/types.ts';

export const load = async ({ fetch, params }) => {
	const path = `countries/${encodeURIComponent(params.slug)}/`;
	const [country, charts, countries, follow] = await Promise.all([
		api<Country>(fetch, path),
		api<CountryCharts>(fetch, `${path}charts/`),
		api<CountryCard[]>(fetch, 'countries/'),
		api<{ open: boolean }>(fetch, 'follow/')
	]);
	return {
		languages: country.languages,
		country,
		charts,
		countries,
		where: whereNext(country.slug, countries),
		day: utcDay(),
		follow: follow.open
	};
};
