import { error } from '@sveltejs/kit';
import { api } from '#lib/server/api.ts';
import type { Hundred } from '#lib/types.ts';

export const load = async ({ fetch, params }) => {
	const set = (await api<Hundred[]>(fetch, 'hundred/')).find((s) => s.key === params.key);
	if (!set) error(404);
	return { set };
};
