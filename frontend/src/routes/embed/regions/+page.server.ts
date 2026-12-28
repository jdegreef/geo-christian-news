import { api } from '#lib/server/api.ts';
import type { ThenAndNow } from '#lib/types.ts';

export const load = async ({ fetch }) => {
	const { then, now, sources, regions } = await api<ThenAndNow>(fetch, 'then-and-now/');
	return { chart: { then, now, sources, regions } };
};
