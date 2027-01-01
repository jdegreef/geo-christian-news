import { api } from '#lib/server/api.ts';
import type { PersecutionHub } from '#lib/types.ts';

export const load = async ({ fetch }) => {
	const { languages, finished, history_photo, history, witnesses } = await api<PersecutionHub>(
		fetch,
		'persecution/'
	);
	return { languages, finished, photo: history_photo, history, witnesses };
};
