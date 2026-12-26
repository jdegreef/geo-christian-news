import { api } from '#lib/server/api.ts';
import type { Country } from '#lib/types.ts';

export const load = async ({ fetch, params }) => ({
	country: await api<Country>(fetch, `countries/${encodeURIComponent(params.slug)}/`)
});
