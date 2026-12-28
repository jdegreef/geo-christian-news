import { api } from '#lib/server/api.ts';
import type { Languages, Story } from '#lib/types.ts';

export const load = async ({ fetch, params }) => {
	const story = await api<Story & { languages: Languages }>(
		fetch,
		`news/${encodeURIComponent(params.key)}/`
	);
	return { languages: story.languages, story };
};
