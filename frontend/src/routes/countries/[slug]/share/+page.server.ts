import { error } from '@sveltejs/kit';
import { api } from '#lib/server/api.ts';
import type { Country } from '#lib/types.ts';

export const load = async ({ fetch, params }) => {
	const country = await api<Country>(fetch, `countries/${encodeURIComponent(params.slug)}/`);
	if (!country.facts.length) error(404);
	return { languages: country.languages, country };
};
