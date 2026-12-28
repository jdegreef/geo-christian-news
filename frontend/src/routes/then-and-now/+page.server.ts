import { api } from '#lib/server/api.ts';
import type { ThenAndNow } from '#lib/types.ts';

export const load = async ({ fetch }) => ({
	data: await api<ThenAndNow>(fetch, 'then-and-now/')
});
