import { api } from '#lib/server/api.ts';
import type { ArticleCard } from '#lib/types.ts';

export const load = async ({ fetch }) => ({
	articles: await api<ArticleCard[]>(fetch, 'articles/')
});
