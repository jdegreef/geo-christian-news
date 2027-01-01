import { api } from '#lib/server/api.ts';
import type { PersecutionHub } from '#lib/types.ts';

export const load = async ({ fetch }) => {
	const { languages, figures, photo, pray_photo } = await api<PersecutionHub>(
		fetch,
		'persecution/'
	);
	return { languages, figures, photos: [photo, pray_photo].filter((p) => p !== null) };
};
