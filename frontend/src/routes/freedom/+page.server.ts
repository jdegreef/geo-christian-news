import { api } from '#lib/server/api.ts';
import type { Freedom } from '#lib/types.ts';

export const load = async ({ fetch }) => ({
	freedom: await api<Freedom>(fetch, 'freedom/')
});
