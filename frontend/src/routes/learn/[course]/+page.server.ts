import { api } from '#lib/server/api.ts';
import type { Course } from '#lib/types.ts';

export const load = async ({ fetch, params }) => {
	const { lessons, ...course } = await api<Course>(
		fetch,
		`learn/courses/${encodeURIComponent(params.course)}/`
	);
	// The list needs only their names; each step has a page of its own.
	const steps = lessons.map(({ number, title, summary }) => ({ number, title, summary }));
	return { course, steps };
};
