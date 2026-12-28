import { fail } from '@sveltejs/kit';
import { api, post } from '#lib/server/api.ts';
import { chosenFrom, countriesByRegion } from '#lib/server/places.ts';

export const load = async ({ fetch, url }) => {
	const [regions, email] = await Promise.all([
		countriesByRegion(fetch),
		api<{ open: boolean }>(fetch, 'follow/')
	]);
	return { regions, chosen: chosenFrom(url, regions).map(({ slug }) => slug), open: email.open };
};

export const actions = {
	default: async ({ fetch, request }) => {
		const sent = await request.formData();
		const email = String(sent.get('email') ?? '').trim();
		const countries = sent.getAll('c').map(String);
		// The hidden field was filled in, so this is a program. Let it think it worked.
		if (sent.get('website')) return { email, status: 204, countries };
		const status = await post(fetch, 'follow/', { email, countries });
		return status === 204
			? { email, status, countries }
			: fail(status, { email, status, countries });
	}
};
