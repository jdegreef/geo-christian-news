import { api } from '#lib/server/api.ts';
import { getLocale } from '#lib/paraglide/runtime.js';
import { placeName, type Needs } from '#lib/types.ts';

export const load = async ({ fetch }) => {
	const { places, regions, sources } = await api<Needs>(fetch, 'needs/');
	const locale = getLocale();
	return {
		regions,
		sources,
		places: places
			.map((place) => ({
				slug: place.slug,
				figures: place.figures,
				// Named here, because a browser may name a country differently.
				name: placeName(place, locale) ?? place.iso2,
				hasPage: place.name !== null
			}))
			.sort((a, b) => a.name.localeCompare(b.name, locale))
	};
};
