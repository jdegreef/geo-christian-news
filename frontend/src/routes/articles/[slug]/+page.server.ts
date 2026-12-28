import { api } from '#lib/server/api.ts';
import type { Article } from '#lib/types.ts';

export const load = async ({ fetch, params }) => {
	const article = await api<Article>(fetch, `articles/${encodeURIComponent(params.slug)}/`);
	return { languages: article.languages, article };
};
