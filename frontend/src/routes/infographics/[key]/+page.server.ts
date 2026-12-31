import { api } from '#lib/server/api.ts';
import type { Explainer, Infographics } from '#lib/types.ts';

export const load = async ({ fetch, params }) => {
	const [explainer, all] = await Promise.all([
		api<Explainer>(fetch, `infographics/${encodeURIComponent(params.key)}/`),
		api<Infographics>(fetch, 'infographics/')
	]);
	return { explainer, others: all.explainers.filter((e) => e.key !== explainer.key) };
};
