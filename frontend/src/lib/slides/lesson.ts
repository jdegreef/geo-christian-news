import { m } from '#lib/paraglide/messages.js';
import { localizeHref } from '#lib/paraglide/runtime.js';
import { SITE_HOST } from '#lib/site.ts';
import { STEP, sourcesIn } from '#lib/learn.ts';
import type { Course, Lesson, Question } from '#lib/types.ts';
import {
	EYEBROW,
	HEADING,
	INNER,
	MARGIN,
	SIDE,
	SMALL,
	WORDS,
	creditRuns,
	dateSlides,
	photoPart,
	rect,
	sourceNote,
	sourceSlides,
	text
} from './pack.ts';
import { HEIGHT, INK, WIDTH, type Part, type Slide } from './slide.ts';

const NAMES = 'ABCDEFGH';

function titleSlide(course: Omit<Course, 'lessons'>, lesson: Lesson): Slide {
	const { photo } = lesson;
	const color = photo ? INK.onPhoto : INK.text;
	const address = localizeHref(`/learn/${course.key}/${lesson.number}`);
	return {
		title: lesson.title,
		parts: [
			...(photo ? [photoPart(photo.folder, photo, { x: 0, y: 0, w: WIDTH, h: HEIGHT }, true)] : []),
			text(
				{ x: MARGIN, y: 3.45, w: INNER, h: 0.4 },
				`${course.title}. ${STEP[course.kind]({ n: String(lesson.number) })}`,
				{ ...EYEBROW, size: 20, color }
			),
			text({ x: MARGIN, y: 3.95, w: INNER, h: 1.4 }, lesson.title, {
				...{ size: 60, font: 'display', bold: true, color, valign: 'middle' }
			}),
			text({ x: MARGIN, y: 5.5, w: 10.5, h: 1 }, lesson.summary, { size: 24, font: 'sans', color }),
			text(
				{ x: MARGIN, y: 6.8, w: INNER, h: 0.3 },
				[
					{ text: SITE_HOST, link: `https://${SITE_HOST}${address}` },
					...(photo ? [{ text: '  |  ' }, ...creditRuns(photo)] : [])
				],
				{ ...SMALL, color }
			)
		],
		notes: [lesson.aim, lesson.welcome && `${m.learn_welcome()}: ${lesson.welcome}`]
			.concat(lesson.leader)
			.filter(Boolean)
			.join('\n\n')
	};
}

const verseSlide = ({ verse, verse_ref, read }: Lesson): Slide => ({
	title: verse_ref,
	parts: [
		rect({ x: MARGIN, y: 1.2, w: 0.05, h: 4.3 }, INK.gold),
		text({ x: MARGIN + 0.5, y: 1.2, w: INNER - 1, h: 4.3 }, verse, {
			...{ size: 38, font: 'display', color: INK.text, valign: 'middle' }
		}),
		text(
			{ x: MARGIN + 0.5, y: 5.8, w: INNER - 1, h: 0.4 },
			m.learn_verse_credit({ ref: verse_ref }),
			{ ...EYEBROW, size: 18 }
		)
	],
	notes: read && m.learn_read({ ref: read })
});

/** A passage beside its photo, or across the whole slide if it has none. */
function passageSlide({ heading, photo, text: runs, sources }: Lesson['passages'][number]): Slide {
	// Each publisher once: the notes name every source in full.
	const publishers = [...new Map(sources.map((s) => [s.publisher, s])).values()];
	const words = runs.map((run) => run.text).join('');
	const box = photo ? WORDS : { x: MARGIN + 0.75, w: INNER - 1.5 };
	const side = photo && { x: 0, y: 0, w: SIDE, h: HEIGHT };
	return {
		title: heading || words,
		parts: [
			...(photo && side ? [photoPart(photo.folder, photo, side)] : []),
			...(heading ? [text({ ...box, y: 0.6, h: 0.9 }, heading, HEADING)] : []),
			text({ ...box, y: heading ? 1.7 : 1, h: heading ? 4.1 : 4.8 }, words, {
				...{ size: photo ? 26 : 32, font: 'sans', color: INK.text },
				valign: heading ? 'top' : 'middle'
			}),
			text(
				{ ...box, y: 6, h: 0.4 },
				publishers.flatMap((s, i) => [
					{ text: i ? '; ' : `${m.source()} ` },
					{ text: s.publisher, link: s.url }
				]),
				SMALL
			),
			...(photo ? [text({ ...box, y: 6.6, h: 0.5 }, creditRuns(photo), SMALL)] : [])
		],
		notes: [words, ...sources.map((source) => sourceNote({ source }))].join('\n')
	};
}

/** Up to four lines in large type, each with its number. */
function listSlide(heading: string, lines: string[], notes = ''): Slide[] {
	if (!lines.length) return [];
	const h = Math.min(4.9 / lines.length, 1.6);
	return [
		{
			title: heading,
			parts: [
				text({ x: MARGIN, y: 0.6, w: INNER, h: 0.9 }, heading, HEADING),
				...lines.flatMap((line, i): Part[] => {
					const y = 1.8 + i * h;
					return [
						text({ x: MARGIN, y, w: 0.8, h: h - 0.15 }, String(i + 1), {
							...{ size: 34, font: 'display', bold: true, color: INK.ochre, valign: 'middle' }
						}),
						text({ x: MARGIN + 0.9, y, w: INNER - 0.9, h: h - 0.15 }, line, {
							...{ size: 25, font: 'sans', color: INK.text, valign: 'middle' }
						})
					];
				})
			],
			notes
		}
	];
}

/** A question for the room. The answer is in the notes, where only the leader sees it. */
const quizSlide = ({ question, answers, answer, reply, source }: Question): Slide => ({
	title: question,
	parts: [
		text({ x: MARGIN, y: 0.6, w: INNER, h: 0.4 }, m.learn_check(), EYEBROW),
		text({ x: MARGIN, y: 1.1, w: INNER, h: 1.5 }, question, HEADING),
		...answers.flatMap((line, i): Part[] => {
			const y = 2.95 + i * (3.8 / answers.length);
			const h = 3.8 / answers.length - 0.2;
			return [
				rect({ x: MARGIN, y, w: INNER, h }, INK.soft),
				text({ x: MARGIN + 0.3, y, w: 0.6, h }, NAMES[i], {
					...{ size: 24, font: 'display', bold: true, color: INK.accent, valign: 'middle' }
				}),
				text({ x: MARGIN + 1, y, w: INNER - 1.3, h }, line, {
					...{ size: 24, font: 'sans', color: INK.text, valign: 'middle' }
				})
			];
		})
	],
	notes: `${NAMES[answer]}. ${answers[answer]}. ${reply}\n${source ? sourceNote({ source }) : ''}`
});

const praySlide = ({ prayers, action, photo }: Lesson): Slide => ({
	title: m.learn_pray(),
	parts: [
		...(photo ? [photoPart(photo.folder, photo, { x: 0, y: 0, w: SIDE, h: HEIGHT })] : []),
		text({ ...WORDS, y: 0.6, h: 0.9 }, m.learn_pray(), HEADING),
		text({ ...WORDS, y: 1.7, h: action ? 2.8 : 4.4 }, prayers.join(' '), {
			...{ size: 28, font: 'display', color: INK.text, valign: 'middle' }
		}),
		...(action
			? [
					rect({ x: WORDS.x, y: 4.75, w: 1, h: 0.04 }, INK.gold),
					text({ ...WORDS, y: 4.95, h: 0.4 }, m.learn_action(), EYEBROW),
					text({ ...WORDS, y: 5.4, h: 1 }, action, { size: 20, font: 'sans', color: INK.text })
				]
			: []),
		...(photo ? [text({ ...WORDS, y: 6.65, h: 0.45 }, creditRuns(photo), SMALL)] : [])
	],
	notes: [...prayers, action].filter(Boolean).join('\n\n')
});

/** What a leader shows while teaching one part of a course. */
export const lessonSlides = (course: Omit<Course, 'lessons'>, lesson: Lesson): Slide[] => [
	titleSlide(course, lesson),
	...(lesson.verse ? [verseSlide(lesson)] : []),
	...lesson.passages.map(passageSlide),
	...dateSlides(
		m.learn_dates(),
		lesson.dates.map(({ when, text, source }) => ({ label: when, text, source }))
	),
	...listSlide(m.learn_points(), lesson.points),
	...listSlide(m.learn_talk(), lesson.questions),
	...lesson.quiz.map(quizSlide),
	...(lesson.prayers.length ? [praySlide(lesson)] : [])
];

/** The sources of these parts, for the end of a file of slides. */
export const lessonSources = (lessons: Lesson[]): Slide[] =>
	sourceSlides([...new Map(sourcesIn(lessons).map((s) => [s.key, s])).values()]);
