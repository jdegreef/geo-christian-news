import { api } from '#lib/server/api.ts';
import type { CountryFacts } from '#lib/types.ts';

export const load = async ({ fetch }) => ({
	countries: await api<CountryFacts[]>(fetch, 'facts/')
});
