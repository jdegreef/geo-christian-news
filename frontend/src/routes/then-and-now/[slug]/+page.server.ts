import { api } from '#lib/server/api.ts';
import type { CountryThenAndNow } from '#lib/types.ts';

export const load = async ({ fetch, params }) => ({
	country: await api<CountryThenAndNow>(fetch, `then-and-now/${params.slug}/`)
});
