import { api } from '#lib/server/api.ts';
import type { CountryCard } from '#lib/types.ts';

export const load = async ({ fetch }) => ({
	countries: await api<CountryCard[]>(fetch, 'countries/')
});
