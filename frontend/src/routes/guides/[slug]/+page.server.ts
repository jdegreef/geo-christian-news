import { api } from '#lib/server/api.ts';
import { getLocale } from '#lib/paraglide/runtime.js';
import { placeName, type Guide, type GuideCard, type Story } from '#lib/types.ts';

export const load = async ({ fetch, params }) => {
	const [guide, guides] = await Promise.all([
		api<Guide>(fetch, `guides/${encodeURIComponent(params.slug)}/`),
		api<GuideCard[]>(fetch, 'guides/')
	]);
	// The news a "Behind the headline" page explains, as long as it is published.
	const news = guide.stories.length ? await api<Story[]>(fetch, 'news/') : [];
	// Named here, because a browser may name a country differently.
	for (const place of guide.sections.flatMap((section) => section.map?.places ?? [])) {
		place.name = placeName(place, getLocale()) ?? place.iso2;
	}
	return {
		languages: guide.languages,
		guide,
		stories: news.filter((story) => guide.stories.includes(story.key)),
		others: guides.filter((g) => g.key !== guide.key)
	};
};
