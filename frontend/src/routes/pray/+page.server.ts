import { utcDay } from '#lib/dates.svelte.ts';
import { api } from '#lib/server/api.ts';
import type { CountryPrayers } from '#lib/types.ts';

export const load = async ({ fetch }) => ({
	countries: await api<CountryPrayers[]>(fetch, 'prayers/'),
	day: utcDay()
});
