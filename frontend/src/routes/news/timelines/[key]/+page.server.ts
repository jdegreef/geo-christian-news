import { api } from '#lib/server/api.ts';
import type { LongStory, TimelineCard } from '#lib/types.ts';

export const load = async ({ fetch, params }) => {
	const [timeline, all] = await Promise.all([
		api<LongStory>(fetch, `news/timelines/${encodeURIComponent(params.key)}/`),
		api<TimelineCard[]>(fetch, 'news/timelines/')
	]);
	return { timeline, others: all.filter(({ key }) => key !== timeline.key) };
};
