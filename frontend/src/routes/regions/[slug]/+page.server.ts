import { api } from '#lib/server/api.ts';
import { getLocale } from '#lib/paraglide/runtime.js';
import { placeName, type CountryCard, type RegionCard, type RegionPage } from '#lib/types.ts';

export const load = async ({ fetch, params }) => {
	const [region, regions, countries] = await Promise.all([
		api<RegionPage>(fetch, `regions/${encodeURIComponent(params.slug)}/`),
		api<RegionCard[]>(fetch, 'regions/'),
		api<CountryCard[]>(fetch, 'countries/')
	]);
	const locale = getLocale();
	const inside = new Set(region.places.map((place) => place.slug));
	return {
		languages: region.languages,
		region,
		regions,
		countries: countries.filter((c) => inside.has(c.slug)),
		// Named here, because a browser may name a country differently.
		others: region.places
			.filter((place) => !place.has_page)
			.map(({ slug, day, ...place }) => ({
				slug,
				day,
				name: placeName({ slug, ...place }, locale) ?? place.iso2
			}))
			.sort((a, b) => a.name.localeCompare(b.name, locale))
	};
};
