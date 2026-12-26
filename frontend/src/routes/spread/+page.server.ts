import { error } from '@sveltejs/kit';
import { api } from '#lib/server/api.ts';
import type { Milestone } from '#lib/types.ts';

export const load = async ({ fetch }) => {
	const milestones = await api<Milestone[]>(fetch, 'spread/');
	// Not told in this language yet.
	if (!milestones.length) error(404);
	return { milestones };
};
