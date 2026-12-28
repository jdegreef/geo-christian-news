import { api } from '#lib/server/api.ts';
import type { BibleProgress } from '#lib/types.ts';

export const load = async ({ fetch }) => ({
	bible: await api<BibleProgress>(fetch, 'bible/')
});
