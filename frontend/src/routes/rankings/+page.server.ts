import { api } from '#lib/server/api.ts';
import { getLocale } from '#lib/paraglide/runtime.js';
import { placeName, type Ranking } from '#lib/types.ts';

export const load = async ({ fetch }) => {
	const rankings = await api<Ranking[]>(fetch, 'rankings/');
	const locale = getLocale();
	return {
		rankings: rankings.map((ranking) => ({
			...ranking,
			rows: ranking.rows.map(({ slug, rank, value, ...place }) => ({
				slug,
				rank,
				value,
				// Named here, because a browser may name a country differently.
				name: placeName({ slug, ...place }, locale),
				hasPage: place.name !== null
			}))
		}))
	};
};
