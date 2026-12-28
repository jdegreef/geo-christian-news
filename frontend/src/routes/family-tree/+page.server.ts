import { error } from '@sveltejs/kit';
import { api } from '#lib/server/api.ts';
import type { Branch } from '#lib/types.ts';

export const load = async ({ fetch }) => {
	const branches = await api<Branch[]>(fetch, 'family-tree/');
	// Not told in this language yet.
	if (!branches.length) error(404);
	return { branches };
};
