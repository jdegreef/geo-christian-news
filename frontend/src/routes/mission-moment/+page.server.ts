import { utcDay } from '#lib/dates.svelte.ts';
import { api } from '#lib/server/api.ts';
import type { CountryMoments } from '#lib/types.ts';

export const load = async ({ fetch }) => ({
	countries: await api<CountryMoments[]>(fetch, 'moments/'),
	day: utcDay()
});
