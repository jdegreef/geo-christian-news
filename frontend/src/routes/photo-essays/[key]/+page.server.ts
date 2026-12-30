import { api } from '#lib/server/api.ts';
import type { PageCard, PhotoEssay } from '#lib/types.ts';

export const load = async ({ fetch, params }) => {
	const [essay, essays] = await Promise.all([
		api<PhotoEssay>(fetch, `photo-essays/${encodeURIComponent(params.key)}/`),
		api<PageCard[]>(fetch, 'photo-essays/')
	]);
	return { essay, others: essays.filter((e) => e.key !== essay.key) };
};
