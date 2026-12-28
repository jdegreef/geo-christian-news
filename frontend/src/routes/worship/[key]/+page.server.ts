import { api } from '#lib/server/api.ts';
import type { PageCard, WorshipPage } from '#lib/types.ts';

export const load = async ({ fetch, params }) => {
	const [page, pages] = await Promise.all([
		api<WorshipPage>(fetch, `worship/${encodeURIComponent(params.key)}/`),
		api<PageCard[]>(fetch, 'worship/')
	]);
	return { page, others: pages.filter((p) => p.key !== page.key) };
};
