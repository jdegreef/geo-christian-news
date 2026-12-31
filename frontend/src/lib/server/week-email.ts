import { fail, type RequestEvent } from '@sveltejs/kit';
import { baseLocale, getLocale } from '#lib/paraglide/runtime.js';
import { api, post } from '#lib/server/api.ts';

/** The API's name for the weekly briefing, where a country's name would go. */
const WEEK = 'week';

/** Whether readers can ask for the week's news by email. It is written in English only. */
export const weekEmailOpen = async (fetch: typeof globalThis.fetch) =>
	getLocale() === baseLocale && (await api<{ open: boolean }>(fetch, 'follow/')).open;

/** The sign-up form's action, for every page that shows it. */
export const weekEmailActions = {
	default: async ({ fetch, request }: RequestEvent) => {
		const sent = await request.formData();
		const email = String(sent.get('email') ?? '').trim();
		// The hidden field was filled in, so this is a program. Let it think it worked.
		if (sent.get('website')) return { email, status: 204 };
		const status = await post(fetch, 'follow/', { email, countries: [WEEK] });
		return status === 204 ? { email, status } : fail(status, { email, status });
	}
};
