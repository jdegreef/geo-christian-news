import { m } from '#lib/paraglide/messages.js';
import type { CourseCard, Lesson } from '#lib/types.ts';

/** What each kind of course calls its steps. */
export const STEP = {
	journey: m.learn_day,
	group: m.learn_week,
	lessons: m.learn_lesson,
	course: m.learn_part
};
const STEPS = {
	journey: m.learn_days,
	group: m.learn_weeks,
	lessons: m.learn_lessons,
	course: m.learn_parts
};

export const length = ({ kind, count }: CourseCard) => STEPS[kind]({ n: String(count) });

/** Every source of these steps, in the order a reader meets them. */
export const sourcesIn = (lessons: Lesson[]) =>
	lessons.flatMap(({ passages, dates }) => [
		...passages.flatMap(({ sources }) => sources),
		...dates.map(({ source }) => source)
	]);
