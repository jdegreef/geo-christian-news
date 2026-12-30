import { api } from '#lib/server/api.ts';
import type { Country, CountryInfographic } from '#lib/types.ts';

export const load = async ({ fetch, params }) => {
	const slug = encodeURIComponent(params.slug);
	const [country, chosen] = await Promise.all([
		api<Country>(fetch, `countries/${slug}/`),
		api<CountryInfographic>(fetch, `countries/${slug}/infographic/`)
	]);
	return { languages: country.languages, country, chosen };
};
