import { api } from '#lib/server/api.ts';
import { getLocale } from '#lib/paraglide/runtime.js';
import { placeName, type TopicCard, type TopicPage } from '#lib/types.ts';

/** How many countries of a ranking to show. The rest are on /rankings. */
const TOP = 10;

export const load = async ({ fetch, params }) => {
	const [topic, topics] = await Promise.all([
		api<TopicPage>(fetch, `topics/${encodeURIComponent(params.slug)}/`),
		api<TopicCard[]>(fetch, 'topics/')
	]);
	const locale = getLocale();
	return {
		languages: topic.languages,
		topic,
		topics: topics.map(({ slug, name }) => ({ slug, name })),
		ranking: topic.ranking && {
			measure: topic.ranking.measure,
			source: topic.ranking.source,
			rows: topic.ranking.rows.slice(0, TOP).map((row) => ({
				slug: row.slug,
				rank: row.rank,
				value: row.value,
				// Named here, because a browser may name a country differently.
				name: placeName(row, locale),
				hasPage: row.name !== null
			}))
		}
	};
};
