import { api } from '#lib/server/api.ts';
import type { NewsSource } from '#lib/types.ts';

export const load = async ({ fetch }) => ({
	sources: await api<NewsSource[]>(fetch, 'news/sources/')
});
