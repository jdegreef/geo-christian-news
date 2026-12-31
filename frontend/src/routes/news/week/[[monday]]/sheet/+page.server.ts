import { error, redirect } from '@sveltejs/kit';
import { localizeHref } from '#lib/paraglide/runtime.js';
import { api } from '#lib/server/api.ts';
import type { NewsWeek } from '#lib/types.ts';

export const load = async ({ fetch, params }) => {
	const week = await api<NewsWeek>(
		fetch,
		'news/week/',
		params.monday === undefined ? {} : { of: params.monday }
	);
	if (params.monday !== undefined && params.monday !== week.monday) {
		redirect(307, localizeHref(`/news/week/${week.monday}/sheet`));
	}
	if (!week.stories.length) error(404);
	return { week };
};
