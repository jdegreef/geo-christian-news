import { api } from '#lib/server/api.ts';
import type { PersecutionCountries, PersecutionHub } from '#lib/types.ts';

export const load = async ({ fetch }) => {
	const [{ languages, finished }, places] = await Promise.all([
		api<PersecutionHub>(fetch, 'persecution/'),
		api<PersecutionCountries>(fetch, 'persecution/countries/')
	]);
	return { languages, finished, places };
};
