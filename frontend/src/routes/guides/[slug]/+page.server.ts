import { api } from '#lib/server/api.ts';
import type { Guide, GuideCard } from '#lib/types.ts';

export const load = async ({ fetch, params }) => {
	const [guide, guides] = await Promise.all([
		api<Guide>(fetch, `guides/${encodeURIComponent(params.slug)}/`),
		api<GuideCard[]>(fetch, 'guides/')
	]);
	return { guide, others: guides.filter((g) => g.key !== guide.key) };
};
