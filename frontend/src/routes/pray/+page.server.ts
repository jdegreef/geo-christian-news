import { api } from '#lib/server/api.ts';
import type { CountryPrayers } from '#lib/types.ts';

export const load = async ({ fetch }) => ({
	countries: await api<CountryPrayers[]>(fetch, 'prayers/'),
	weekday: new Date().getUTCDay()
});
