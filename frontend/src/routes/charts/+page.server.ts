import { api } from '#lib/server/api.ts';
import { hundred } from '#lib/slides/pack.ts';
import type { CountryCard, Hundred } from '#lib/types.ts';

export const load = async ({ fetch }) => {
	const [sets, countries] = await Promise.all([
		api<Hundred[]>(fetch, 'hundred/'),
		api<CountryCard[]>(fetch, 'countries/')
	]);
	return {
		sets: sets.map(({ key, title, year }) => ({ key, title, year })),
		countries: countries.filter((c) => hundred(c)).map(({ slug, name }) => ({ slug, name }))
	};
};
