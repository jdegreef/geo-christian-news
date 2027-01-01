import { fail } from '@sveltejs/kit';
import { parseDay, utcDay } from '#lib/dates.svelte.ts';
import { baseLocale, getLocale } from '#lib/paraglide/runtime.js';
import { api, post } from '#lib/server/api.ts';
import type { CountryPrayers, DayPrayer } from '#lib/types.ts';

export const load = async ({ fetch, url }) => {
	const today = utcDay();
	/** A day someone picked in the calendar, or was sent a link to. */
	const chosen = parseDay(url.searchParams.get('day'));
	// The reader's day may be the one before or after the server's, and the page shows six more.
	const from = (chosen ?? today) - 1;
	const [days, countries, email] = await Promise.all([
		api<DayPrayer[]>(fetch, 'prayers/days/', { from: String(from), count: '9', full: '1' }),
		api<CountryPrayers[]>(fetch, 'prayers/'),
		api<{ open: boolean }>(fetch, 'subscribe/')
	]);
	// The daily email is written in English only.
	email.open &&= getLocale() === baseLocale;
	return { days, countries, email, today, chosen };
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
