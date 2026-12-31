import { error } from '@sveltejs/kit';
import { api } from '#lib/server/api.ts';
import type { GlossaryWord } from '#lib/types.ts';

export const load = async ({ fetch }) => {
	const words = await api<GlossaryWord[]>(fetch, 'learn/words/');
	// Not written in this language yet.
	if (!words.length) error(404);
	return { words };
};
