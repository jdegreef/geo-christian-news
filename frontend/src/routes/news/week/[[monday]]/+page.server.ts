import { redirect } from '@sveltejs/kit';
import { localizeHref } from '#lib/paraglide/runtime.js';
import { api } from '#lib/server/api.ts';
import { weekEmailActions, weekEmailOpen } from '#lib/server/week-email.ts';
import type { NewsWeek } from '#lib/types.ts';

export const load = async ({ fetch, params }) => {
	const week = await api<NewsWeek>(
		fetch,
		'news/week/',
		params.monday === undefined ? {} : { of: params.monday }
	);
	// Any day finds its week, but a week has one address.
	if (params.monday !== undefined && params.monday !== week.monday) {
		redirect(307, localizeHref(`/news/week/${week.monday}`));
	}
	return { week, weekEmail: await weekEmailOpen(fetch) };
};

export const actions = weekEmailActions;
