import { api } from '#lib/server/api.ts';
import type { PageCard } from '#lib/types.ts';

export const load = async ({ fetch }) => ({
	essays: await api<PageCard[]>(fetch, 'photo-essays/')
});
