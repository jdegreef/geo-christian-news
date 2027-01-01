import { utcDay } from '#lib/dates.svelte.ts';
import { api } from '#lib/server/api.ts';
import type { PersecutionHub } from '#lib/types.ts';

export const load = async ({ fetch }) => {
	const { languages, finished, pray_photo, week } = await api<PersecutionHub>(
		fetch,
		'persecution/'
	);
	return { languages, finished, photo: pray_photo, week, day: utcDay() };
};
