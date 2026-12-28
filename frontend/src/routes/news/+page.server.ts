import { error } from '@sveltejs/kit';
import { getLocale } from '#lib/paraglide/runtime.js';
import { api } from '#lib/server/api.ts';
import { placeName, type Named, type Story } from '#lib/types.ts';

export const load = async ({ fetch, url }) => {
	const all = await api<Story[]>(fetch, 'news/');
	const locale = getLocale();

	const places = new Map<string, Named & { has_page: boolean; count: number }>();
	const topics = new Map<string, Named>();
	for (const story of all) {
		for (const place of story.countries) {
			const seen = places.get(place.slug);
			places.set(place.slug, {
				slug: place.slug,
				name: placeName(place, locale) ?? place.iso2,
				has_page: place.name !== null,
				count: (seen?.count ?? 0) + 1
			});
		}
		for (const topic of story.topics) topics.set(topic.slug, topic);
	}

	const country = url.searchParams.get('country');
	const topic = url.searchParams.get('topic');
	const place = country ? places.get(country) : undefined;
	const subject = topic ? topics.get(topic) : undefined;
	// A country or subject we have no news about.
	if ((country && !place) || (topic && !subject)) error(404);

	const by_name = (a: Named, b: Named) => a.name.localeCompare(b.name, locale);
	return {
		stories: all.filter(
			(story) =>
				(!place || story.countries.some((c) => c.slug === place.slug)) &&
				(!subject || story.topics.some((t) => t.slug === subject.slug))
		),
		place,
		subject,
		places: [...places.values()].sort(by_name),
		topics: [...topics.values()].sort(by_name)
	};
};
