import { api } from '#lib/server/api.ts';
import type { Missionaries } from '#lib/types.ts';

export const load = async ({ fetch }) => ({
	mission: await api<Missionaries>(fetch, 'missionaries/')
});
