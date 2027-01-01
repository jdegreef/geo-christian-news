import { api } from '#lib/server/api.ts';
import type { DayOfPrayer } from '#lib/types.ts';

export const load = async ({ fetch }) => {
	const day = await api<DayOfPrayer>(fetch, 'persecution/day-of-prayer/');
	return { languages: day.languages, day };
};
