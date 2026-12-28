import { COLLECTIONS } from '#lib/collections.ts';
import { api } from '#lib/server/api.ts';
import type { PicturedArticle } from '#lib/types.ts';

export const load = async ({ fetch, params }) => {
	const { kind } = COLLECTIONS.find((c) => c.path === `/${params.collection}`)!;
	return { kind, articles: await api<PicturedArticle[]>(fetch, `articles/?kind=${kind}`) };
};
