import { utcDay } from '#lib/dates.svelte.ts';
import { api } from '#lib/server/api.ts';
import type { CountryFacts, Line, TopicCard, TopicPage } from '#lib/types.ts';

/** How many facts the page opens with. */
const TODAY = 6;

/** A fact each from countries spread along the list. Every day moves on to the next ones. */
function factsOn(day: number, countries: CountryFacts[]): Line[] {
	const count = Math.min(TODAY, countries.length);
	const gap = Math.floor(countries.length / count);
	return Array.from({ length: count }, (_, i) => {
		const { slug, name, facts } = countries[(day + i * gap) % countries.length];
		return { ...facts[day % facts.length], country: { slug, name } };
	});
}

/** One country's facts, one topic's, or a few for today: never every fact at once. */
export const load = async ({ fetch, url }) => {
	const [countries, topics] = await Promise.all([
		api<CountryFacts[]>(fetch, 'facts/'),
		api<TopicCard[]>(fetch, 'topics/')
	]);
	const country = countries.find((c) => c.slug === url.searchParams.get('country'));
	const topic = country ? undefined : topics.find((t) => t.slug === url.searchParams.get('topic'));
	const facts = country
		? country.facts
		: topic
			? (await api<TopicPage>(fetch, `topics/${topic.slug}/`)).facts
			: factsOn(utcDay(), countries);
	return {
		listed: countries.some((c) => c.finished),
		countries: countries.map(({ slug, name }) => ({ slug, name })),
		topics: topics.map(({ slug, name }) => ({ slug, name })),
		country: country && { slug: country.slug, name: country.name },
		topic: topic && { slug: topic.slug, name: topic.name },
		facts
	};
};
