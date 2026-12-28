import { error } from '@sveltejs/kit';
import { api } from '#lib/server/api.ts';
import { hundred } from '#lib/slides/pack.ts';
import { sourcesOf, type Country } from '#lib/types.ts';

export const load = async ({ fetch, params }) => {
	const country = await api<Country>(fetch, `countries/${params.slug}/`);
	const people = hundred(country);
	if (!people) error(404);
	return {
		slug: country.slug,
		name: country.name,
		christian: people[0].value,
		muslim: people[1].value,
		sources: sourcesOf(people)
	};
};
