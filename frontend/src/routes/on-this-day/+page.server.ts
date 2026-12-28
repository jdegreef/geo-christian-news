import { isoDay, parseDay, utcDay } from '#lib/dates.svelte.ts';
import { api } from '#lib/server/api.ts';
import type { Anniversary } from '#lib/types.ts';

export const load = async ({ fetch, url }) => {
	const today = utcDay();
	/** A day someone chose, or was sent a link to. */
	const chosen = parseDay(url.searchParams.get('day'));
	// The reader's day may be the one before or after the server's, and the page shows six more.
	const events = await api<Anniversary[]>(fetch, 'on-this-day/', {
		from: isoDay((chosen ?? today) - 1),
		days: '9'
	});
	return { events, today, chosen };
};
