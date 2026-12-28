import { error } from '@sveltejs/kit';
import { getLocale } from '#lib/paraglide/runtime.js';
import { api } from '#lib/server/api.ts';
import { placeName, type Named, type Place, type Story } from '#lib/types.ts';

export const load = async ({ fetch, url }) => {
	const all = await api<Story[]>(fetch, 'news/');
	const locale = getLocale();

	const places = new Map<string, Place & { count: number }>();
	const topics = new Map<string, Named>();
	for (const story of all) {
		for (const place of story.countries) {
			places.set(place.slug, { ...place, count: (places.get(place.slug)?.count ?? 0) + 1 });
		}
		for (const topic of story.topics) topics.set(topic.slug, topic);
	}

	const country = url.searchParams.get('country');
	const topic = url.searchParams.get('topic');
	const place = country ? places.get(country) : undefined;
	const subject = topic ? topics.get(topic) : undefined;
	// A country or subject we have no news about.
	if ((country && !place) || (topic && !subject)) error(404);

	const name = (place: Place) => placeName(place, locale) ?? place.iso2;
	return {
		stories: all.filter(
			(story) =>
				(!place || story.countries.some((c) => c.slug === place.slug)) &&
				(!subject || story.topics.some((t) => t.slug === subject.slug))
		),
		place,
		subject,
		places: [...places.values()].sort((a, b) => name(a).localeCompare(name(b), locale)),
		topics: [...topics.values()].sort((a, b) => a.name.localeCompare(b.name, locale))
	};
};
