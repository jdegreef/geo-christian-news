import { api } from '#lib/server/api.ts';
import type { PersecutionCountries, PersecutionProfile } from '#lib/types.ts';

export const load = async ({ fetch, url }) => {
	const { countries } = await api<PersecutionCountries>(fetch, 'persecution/countries/');
	const known = (slug: string | null) => countries.find((c) => c.slug === slug)?.slug;
	const a = known(url.searchParams.get('a')) ?? countries[0].slug;
	// The other one is never the same country.
	const b =
		[known(url.searchParams.get('b')), ...countries.map((c) => c.slug)].find(
			(slug) => slug && slug !== a
		) ?? a;
	const pair = await Promise.all(
		[a, b].map((slug) => api<PersecutionProfile>(fetch, `persecution/countries/${slug}/`))
	);
	return {
		languages: pair[0].languages,
		pair,
		names: countries.map(({ slug, name }) => ({ slug, name }))
	};
};
