import { api } from '#lib/server/api.ts';
import { weekEmailActions, weekEmailOpen } from '#lib/server/week-email.ts';
import type { CountryCard, Languages, Story } from '#lib/types.ts';

export const load = async ({ fetch, params }) => {
	const [story, all, countries, weekEmail] = await Promise.all([
		api<Story & { languages: Languages }>(fetch, `news/${encodeURIComponent(params.key)}/`),
		api<Story[]>(fetch, 'news/'),
		api<CountryCard[]>(fetch, 'countries/'),
		weekEmailOpen(fetch)
	]);
	const slugs = story.countries.map((place) => place.slug);
	const topics = story.topics.map((topic) => topic.slug);
	/** Stories from the same country come first, then those on the same subject, then the newest. */
	const nearness = (other: Story) =>
		other.countries.some((place) => slugs.includes(place.slug))
			? 2
			: other.topics.some((topic) => topics.includes(topic.slug))
				? 1
				: 0;
	return {
		languages: story.languages,
		story,
		weekEmail,
		more: all
			.filter((other) => other.key !== story.key)
			.sort((a, b) => nearness(b) - nearness(a))
			.slice(0, 3),
		/** Those of the story's countries that have a page. */
		countries: countries.filter((country) => slugs.includes(country.slug))
	};
};

export const actions = weekEmailActions;
