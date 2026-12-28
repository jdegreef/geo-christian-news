import { api } from '#lib/server/api.ts';
import type { CountryFreedom } from '#lib/types.ts';

export const load = async ({ fetch, params }) => ({
	country: await api<CountryFreedom>(fetch, `freedom/${params.slug}/`)
});
