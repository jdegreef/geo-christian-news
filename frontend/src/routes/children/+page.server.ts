import { api } from '#lib/server/api.ts';
import type { ChildrensCard } from '#lib/types.ts';

export const load = async ({ fetch }) => ({
	countries: await api<ChildrensCard[]>(fetch, 'children/')
});
