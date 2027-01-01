import { api } from '#lib/server/api.ts';
import type { PersecutionProfile } from '#lib/types.ts';

export const load = async ({ fetch, params }) => {
	const profile = await api<PersecutionProfile>(
		fetch,
		`persecution/countries/${encodeURIComponent(params.slug)}/`
	);
	return { languages: profile.languages, profile };
};
