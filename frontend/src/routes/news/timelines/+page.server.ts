import { api } from '#lib/server/api.ts';
import type { TimelineCard } from '#lib/types.ts';

export const load = async ({ fetch }) => ({
	timelines: await api<TimelineCard[]>(fetch, 'news/timelines/')
});
