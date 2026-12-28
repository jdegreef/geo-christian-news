import { api } from '#lib/server/api.ts';
import type { Feast } from '#lib/types.ts';

export const load = async ({ fetch }) => ({
	feasts: await api<Feast[]>(fetch, 'church-calendar/')
});
