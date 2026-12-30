import { api } from '#lib/server/api.ts';
import type { Library } from '#lib/types.ts';

const ASKED = ['q', 'country', 'topic', 'kind', 'page'] as const;

export const load = async ({ fetch, url }) => {
	const asked = Object.fromEntries(
		ASKED.map((key) => [key, url.searchParams.get(key) ?? ''])
	) as Record<(typeof ASKED)[number], string>;
	return { asked, library: await api<Library>(fetch, 'library/', asked) };
};
