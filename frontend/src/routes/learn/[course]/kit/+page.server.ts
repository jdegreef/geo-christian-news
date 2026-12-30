import { api } from '#lib/server/api.ts';
import type { Course } from '#lib/types.ts';

export const load = async ({ fetch, params }) => ({
	course: await api<Course>(fetch, `learn/courses/${encodeURIComponent(params.course)}/`)
});
