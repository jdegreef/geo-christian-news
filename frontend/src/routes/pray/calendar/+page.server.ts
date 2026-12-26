import { utcDay } from '#lib/dates.svelte.ts';
import { api } from '#lib/server/api.ts';
import type { DayPrayer } from '#lib/types.ts';

export const load = async ({ fetch }) => {
	const today = utcDay();
	const days = await api<DayPrayer[]>(fetch, 'prayers/days/', { from: String(today) });
	return {
		// Only what the list shows: the prayers themselves are long.
		days: days.map(({ day, slug, name, title }) => ({ day, slug, name, title }))
	};
};
