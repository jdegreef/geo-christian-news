import { api } from '#lib/server/api.ts';
import type { Story } from '#lib/types.ts';

export const load = async ({ fetch, params }) => ({
	story: await api<Story>(fetch, `news/${encodeURIComponent(params.key)}/`)
});
