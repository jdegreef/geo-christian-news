import { api } from '#lib/server/api.ts';
import { whereNext } from '#lib/server/next.ts';
import type { CountryCard, History } from '#lib/types.ts';

export const load = async ({ fetch, params }) => {
	const [history, countries] = await Promise.all([
		api<History>(fetch, `countries/${encodeURIComponent(params.slug)}/history/`),
		api<CountryCard[]>(fetch, 'countries/')
	]);
	// The next one here is the next history to read. The nearest open their own pages.
	const written = countries.filter((c) => c.has_history_page);
	return {
		languages: history.languages,
		history,
		where: {
			next: whereNext(history.slug, written).next,
			nearest: whereNext(history.slug, countries).nearest
		}
	};
};
