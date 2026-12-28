import { api } from '#lib/server/api.ts';
import type { Guide, GuideCard, Story } from '#lib/types.ts';

export const load = async ({ fetch, params }) => {
	const [guide, guides] = await Promise.all([
		api<Guide>(fetch, `guides/${encodeURIComponent(params.slug)}/`),
		api<GuideCard[]>(fetch, 'guides/')
	]);
	// The news a "Behind the headline" page explains, as long as it is published.
	const news = guide.stories.length ? await api<Story[]>(fetch, 'news/') : [];
	return {
		languages: guide.languages,
		guide,
		stories: news.filter((story) => guide.stories.includes(story.key)),
		others: guides.filter((g) => g.key !== guide.key)
	};
};
