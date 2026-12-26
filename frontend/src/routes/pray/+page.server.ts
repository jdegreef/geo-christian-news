import { fail } from '@sveltejs/kit';
import { utcDay } from '#lib/dates.svelte.ts';
import { api, post } from '#lib/server/api.ts';
import type { CountryPrayers } from '#lib/types.ts';

export const load = async ({ fetch }) => {
	const [countries, email] = await Promise.all([
		api<CountryPrayers[]>(fetch, 'prayers/'),
		api<{ open: boolean }>(fetch, 'subscribe/')
	]);
	return { countries, email, day: utcDay() };
};

export const actions = {
	default: async ({ fetch, request }) => {
		const sent = await request.formData();
		const email = String(sent.get('email') ?? '').trim();
		// The hidden field was filled in, so this is a program. Let it think it worked.
		if (sent.get('website')) return { email, status: 204 };
		const status = await post(fetch, 'subscribe/', { email });
		return status === 204 ? { email, status } : fail(status, { email, status });
	}
};
