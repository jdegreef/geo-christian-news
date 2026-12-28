import { api } from '#lib/server/api.ts';
import type { Hundred } from '#lib/types.ts';

export const load = async ({ fetch }) => ({
	sets: await api<Hundred[]>(fetch, 'hundred/')
});
