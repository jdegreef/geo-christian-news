import { api } from '#lib/server/api.ts';
import type { History } from '#lib/types.ts';

export const load = async ({ fetch, params }) => ({
	history: await api<History>(fetch, `countries/${encodeURIComponent(params.slug)}/history/`)
});
