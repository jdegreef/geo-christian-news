import { api } from '#lib/server/api.ts';

export const load = async ({ fetch }) => ({
	files: await api<{ key: string; rows: number }[]>(fetch, 'downloads/')
});
