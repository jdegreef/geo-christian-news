import { error } from '@sveltejs/kit';
import { api } from '#lib/server/api.ts';
import type { Course } from '#lib/types.ts';

export const load = async ({ fetch, params }) => {
	const { lessons, ...course } = await api<Course>(
		fetch,
		`learn/courses/${encodeURIComponent(params.course)}/`
	);
	const at = lessons.findIndex(({ number }) => String(number) === params.lesson);
	if (at < 0) error(404);
	const link = (i: number) =>
		lessons[i] ? { number: lessons[i].number, title: lessons[i].title } : null;
	return { course, lesson: lessons[at], previous: link(at - 1), next: link(at + 1) };
};
