import { api } from '#lib/server/api.ts';
import type { PersecutionSubject } from '#lib/types.ts';

export const load = async ({ fetch, params }) => {
	const subject = await api<PersecutionSubject>(
		fetch,
		`persecution/${encodeURIComponent(params.key)}/`
	);
	return { languages: subject.languages, subject };
};
