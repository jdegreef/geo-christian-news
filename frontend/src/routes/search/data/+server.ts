import { json } from '@sveltejs/kit';
import { api } from '#lib/server/api.ts';
import type { Found } from '#lib/search.ts';

/** Results for the pop-up search. The browser can't reach the API itself. */
export const GET = async ({ fetch, url }) =>
	json(await api<Found>(fetch, 'search/', { q: url.searchParams.get('q') ?? '', limit: '3' }));
