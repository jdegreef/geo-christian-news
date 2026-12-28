import { error } from '@sveltejs/kit';
import { api } from '#lib/server/api.ts';
import type { Anniversary } from '#lib/types.ts';

// A leap year, so that 29 February is among its days.
const YEAR = 2028;

export const load = async ({ fetch, params }) => {
	const month = Number(params.month);
	if (!/^\d{1,2}$/.test(params.month) || month < 1 || month > 12) error(404);
	const days = new Date(Date.UTC(YEAR, month, 0)).getUTCDate();
	const from = `${YEAR}-${String(month).padStart(2, '0')}-01`;
	return {
		month,
		events: await api<Anniversary[]>(fetch, 'on-this-day/', { from, days: String(days) })
	};
};
