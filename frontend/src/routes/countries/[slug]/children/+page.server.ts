import { api } from '#lib/server/api.ts';
import { countryMap } from '#lib/server/map.ts';
import type { ChildrensCard, ChildrensPage } from '#lib/types.ts';

export const load = async ({ fetch, params }) => {
	const [country, countries] = await Promise.all([
		api<ChildrensPage>(fetch, `countries/${encodeURIComponent(params.slug)}/children/`),
		api<ChildrensCard[]>(fetch, 'children/')
	]);
	return {
		languages: country.languages,
		country,
		others: countries.filter((c) => c.slug !== country.slug),
		map: countryMap(country.slug)
	};
};
