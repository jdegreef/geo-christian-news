import { utcDay } from '#lib/dates.svelte.ts';
import { api } from '#lib/server/api.ts';
import type { PersecutionCountries, PersecutionHub } from '#lib/types.ts';

export const load = async ({ fetch }) => {
	const [hub, places] = await Promise.all([
		api<PersecutionHub>(fetch, 'persecution/'),
		api<PersecutionCountries>(fetch, 'persecution/countries/')
	]);
	return {
		languages: hub.languages,
		// The history has a page of its own.
		hub: { ...hub, history: undefined },
		year: places.year,
		places: { source: places.source, countries: places.countries },
		day: utcDay()
	};
};
