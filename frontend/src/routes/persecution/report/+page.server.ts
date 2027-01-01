import { api } from '#lib/server/api.ts';
import type { PersecutionCountries, PersecutionHub } from '#lib/types.ts';

export const load = async ({ fetch }) => {
	const [hub, places] = await Promise.all([
		api<PersecutionHub>(fetch, 'persecution/'),
		api<PersecutionCountries>(fetch, 'persecution/countries/')
	]);
	const { languages, finished, minute, figures, subjects, week } = hub;
	return {
		languages,
		finished,
		minute,
		figures,
		forms: subjects
			.filter((s) => s.kind === 'pressure')
			.map(({ title, summary }) => ({ title, summary })),
		week,
		places
	};
};
