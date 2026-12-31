import { api } from '#lib/server/api.ts';
import type { Infographics } from '#lib/types.ts';

export const load = async ({ fetch }) => ({
	pages: await api<Infographics>(fetch, 'infographics/')
});
