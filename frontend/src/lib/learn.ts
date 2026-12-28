import { m } from '#lib/paraglide/messages.js';
import type { CourseCard } from '#lib/types.ts';

/** What each kind of course calls its steps. */
export const STEP = { journey: m.learn_day, group: m.learn_week, lessons: m.learn_lesson };
const STEPS = { journey: m.learn_days, group: m.learn_weeks, lessons: m.learn_lessons };

export const length = ({ kind, count }: CourseCard) => STEPS[kind]({ n: String(count) });
