import { api } from '#lib/server/api.ts';
import type { PageCard } from '#lib/types.ts';

export const load = async ({ fetch }) => ({
	pages: await api<PageCard[]>(fetch, 'worship/')
});
