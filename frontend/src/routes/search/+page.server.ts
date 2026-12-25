import { api } from '#lib/server/api.ts';
import { kinds, type Found } from '#lib/search.ts';
import type { CountryCard } from '#lib/types.ts';

const PAGE = 20;

export const load = async ({ fetch, url }) => {
	const q = url.searchParams.get('q') ?? '';
	const type = kinds.find((k) => k.type === url.searchParams.get('type'))?.type;
	const asked = Number(url.searchParams.get('limit'));
	const limit = type ? (Number.isInteger(asked) && asked > PAGE ? Math.min(asked, 500) : PAGE) : 5;
	const [found, countries] = await Promise.all([
		api<Found>(fetch, 'search/', { q, limit: String(limit), ...(type && { type }) }),
		api<CountryCard[]>(fetch, 'countries/')
	]);
	return { found, type, limit, countries: countries.map(({ slug, name }) => ({ slug, name })) };
};
