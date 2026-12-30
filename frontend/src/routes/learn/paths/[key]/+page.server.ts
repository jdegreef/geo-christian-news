import { api } from '#lib/server/api.ts';
import type { Learn, Path } from '#lib/types.ts';

export const load = async ({ fetch, params }) => {
	const [path, { paths }] = await Promise.all([
		api<Path>(fetch, `learn/paths/${encodeURIComponent(params.key)}/`),
		api<Learn>(fetch, 'learn/')
	]);
	return { path, others: paths.filter(({ key }) => key !== path.key) };
};
