import { api } from '#lib/server/api.ts';
import type { PersecutionGroups } from '#lib/types.ts';

export const load = async ({ fetch }) => {
	const found = await api<PersecutionGroups>(fetch, 'persecution/organisations/');
	return { languages: found.languages, found };
};
