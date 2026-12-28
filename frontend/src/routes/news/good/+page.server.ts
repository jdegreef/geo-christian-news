import { getLocale } from '#lib/paraglide/runtime.js';
import { api } from '#lib/server/api.ts';
import { placeName, type Ranking, type Story } from '#lib/types.ts';

const SHOWN = 10;

export const load = async ({ fetch }) => {
	const { stories, growth } = await api<{ stories: Story[]; growth: Ranking }>(fetch, 'news/good/');
	const locale = getLocale();
	return {
		stories,
		source: growth.source,
		growth: growth.rows.slice(0, SHOWN).map(({ slug, iso2, name, value }) => ({
			slug,
			value,
			// Named here, because a browser may name a country differently.
			name: placeName({ slug, iso2, name }, locale),
			hasPage: name !== null
		}))
	};
};
