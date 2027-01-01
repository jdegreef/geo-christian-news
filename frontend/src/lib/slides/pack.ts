import { percent } from '#lib/numbers.ts';
import { m } from '#lib/paraglide/messages.js';
import { getLocale, localizeHref } from '#lib/paraglide/runtime.js';
import { SITE_HOST } from '#lib/site.ts';
import {
	figure,
	type Country,
	type Figure,
	type Line,
	type Moment,
	type Photo,
	type Source
} from '#lib/types.ts';
import { sourcesOf } from '#lib/types.ts';
import {
	HEIGHT,
	INK,
	WIDTH,
	type Box,
	type Part,
	type PhotoPart,
	type Run,
	type Slide,
	type TextPart
} from './slide.ts';

export const MARGIN = 0.75;
export const INNER = WIDTH - 2 * MARGIN;
/** Where the words start on a slide with a photo down its side, and how wide they run. */
export const SIDE = 5.4;
export const WORDS = { x: SIDE + 0.7, w: WIDTH - SIDE - 1.4 };

type Style = Omit<TextPart, 'kind' | 'runs' | keyof Box>;
export const HEADING: Style = {
	size: 34,
	font: 'display',
	bold: true,
	color: INK.text,
	valign: 'middle'
};
export const EYEBROW: Style = { size: 16, font: 'sans', bold: true, color: INK.accent };
export const SMALL: Style = { size: 11, font: 'sans', color: INK.muted };

export const text = (box: Box, words: string | Run[], style: Style): TextPart => ({
	kind: 'text',
	...box,
	...style,
	runs: typeof words === 'string' ? [{ text: words }] : words
});
export const rect = (box: Box, fill: string): Part => ({ kind: 'rect', ...box, fill });

export const photoPart = (slug: string, photo: Photo, box: Box, shade = false): PhotoPart => ({
	kind: 'photo',
	...box,
	src: `/photos/${slug}/${photo.file}-1600.webp`,
	focus: photo.focus,
	alt: photo.alt,
	shade
});

/** The licences ask for the name, a link to each, and a word about any change. */
export const creditRuns = (photo: Photo): Run[] => [
	// A caption of two sentences ends with its own full stop.
	{ text: `${photo.caption.replace(/\.$/, '')}. ${m.photo_by()} ` },
	{ text: photo.credit.replace(/ \(cropped\)$/, ''), link: photo.source_url },
	{ text: ', ' },
	{ text: photo.license, link: photo.license_url || undefined },
	{ text: ` ${m.pack_cropped()}` }
];

export const sourceRuns = ({ source }: { source: Source }): Run[] => [
	{ text: `${m.source()} ` },
	{ text: source.publisher, link: source.url }
];
export const sourceNote = ({ source }: { source: Source }) =>
	`${m.source()} ${source.publisher}, ${source.title}, ${source.url}`;

export const runsText = (runs: Run[]) => runs.map((run) => run.text).join('');

export const inGroups = <T>(items: T[], most: number): T[][] => {
	const groups = Math.ceil(items.length / most);
	const size = Math.ceil(items.length / groups);
	return Array.from({ length: groups }, (_, i) => items.slice(i * size, (i + 1) * size));
};

/** The few numbers that open a talk or a handout. */
export function keyNumbers(figures: Figure[]) {
	const compact = new Intl.NumberFormat(getLocale(), { notation: 'compact' });
	const newest = (measure: string) =>
		figures
			.filter((f) => f.measure === measure && !f.projection)
			.toSorted((a, b) => b.year - a.year)
			.at(0);
	const show = (
		measure: string,
		format: (n: number) => string,
		label: (words: { year: string }) => string
	) => {
		const f = newest(measure);
		return f
			? [{ value: format(f.value), label: label({ year: String(f.year) }), source: f.source }]
			: [];
	};
	return [
		...show('christians', compact.format, m.christians),
		...show('christian_share', percent, m.christian_share),
		...show('population', compact.format, m.population),
		...show('child_share', percent, m.child_share)
	];
}

function titleSlide(country: Country): Slide {
	const lead = country.photos.at(0);
	const heading = m.pack_church_in({ name: country.name });
	const color = lead ? INK.onPhoto : INK.text;
	return {
		title: heading,
		parts: [
			...(lead ? [photoPart(country.slug, lead, { x: 0, y: 0, w: WIDTH, h: HEIGHT }, true)] : []),
			text({ x: MARGIN, y: 4.1, w: INNER, h: 1.3 }, heading, {
				size: 64,
				font: 'display',
				bold: true,
				color,
				valign: 'bottom'
			}),
			...(country.headline
				? [
						text({ x: MARGIN, y: 5.5, w: 10, h: 0.95 }, country.headline, {
							size: 24,
							font: 'sans',
							color
						})
					]
				: []),
			text(
				{ x: MARGIN, y: 6.8, w: INNER, h: 0.3 },
				[
					{
						text: SITE_HOST,
						link: `https://${SITE_HOST}${localizeHref(`/countries/${country.slug}`)}`
					},
					...(lead ? [{ text: '  |  ' }, ...creditRuns(lead)] : [])
				],
				{ ...SMALL, color }
			)
		],
		notes: [country.headline, country.summary, m.pack_notes()].filter(Boolean).join('\n\n')
	};
}

function numbersSlide(country: Country): Slide {
	const numbers = keyNumbers(country.figures);
	const gap = 0.3;
	const w = (INNER - gap * (numbers.length - 1)) / numbers.length;
	return {
		title: m.pack_numbers(),
		parts: [
			text({ x: MARGIN, y: 0.6, w: INNER, h: 0.9 }, m.pack_numbers(), HEADING),
			...numbers.flatMap((n, i) => {
				const x = MARGIN + i * (w + gap);
				const inner = { x: x + 0.25, w: w - 0.5 };
				return [
					rect({ x, y: 2, w, h: 4 }, INK.soft),
					text({ x, w, y: 2.4, h: 1.1 }, n.value, {
						size: 48,
						font: 'display',
						bold: true,
						color: INK.accent,
						align: 'center',
						valign: 'middle'
					}),
					text({ ...inner, y: 3.6, h: 1.4 }, n.label, {
						size: 20,
						font: 'sans',
						color: INK.text,
						align: 'center'
					}),
					text({ ...inner, y: 5.25, h: 0.5 }, sourceRuns(n), { ...SMALL, align: 'center' })
				];
			})
		],
		notes: numbers.map((n) => `${n.value} ${n.label}. ${sourceNote(n)}`).join('\n')
	};
}

/**
 * The two figures behind "if it were 100 people". Nothing if either is missing, or if Christians
 * are so few that they would round to none: a small church is not no church.
 */
export function hundred({
	figures
}: Pick<Country, 'figures'>): [share: Figure, muslims: Figure] | undefined {
	const share = figure(figures, 'christian_share', 2020);
	const muslims = figure(figures, 'muslim_share', 2020);
	return share && muslims && Math.round(share.value) > 0 ? [share, muslims] : undefined;
}

function hundredSlide(country: Country): Slide[] {
	const pair = hundred(country);
	if (!pair) return [];
	const [share, muslims] = pair;
	const c = Math.round(share.value);
	const u = Math.round(muslims.value);
	const groups = [
		{ n: c, fill: INK.christian, label: m.christian_n({ n: c }) },
		{ n: u, fill: INK.muslim, label: m.muslim_n({ n: u }) },
		{ n: 100 - c - u, fill: INK.other, label: m.other_n({ n: 100 - c - u }) }
	].filter((g) => g.n > 0);
	const fills = groups.flatMap((g) => Array<string>(g.n).fill(g.fill));
	const heading = m.of_100({ name: country.name });
	const step = 0.62;
	return [
		{
			title: `${heading}: ${groups.map((g) => g.label).join(', ')}`,
			parts: [
				...fills.map((fill, i) =>
					rect(
						{
							x: MARGIN + (i % 10) * step,
							y: 0.7 + Math.floor(i / 10) * step,
							w: step - 0.08,
							h: step - 0.08
						},
						fill
					)
				),
				text({ x: 7.6, y: 0.7, w: 5, h: 1.8 }, heading, { ...HEADING, valign: 'top' }),
				...groups.flatMap((g, i) => [
					rect({ x: 7.6, y: 2.95 + i * 0.85, w: 0.45, h: 0.45 }, g.fill),
					text({ x: 8.3, y: 2.9 + i * 0.85, w: 4.3, h: 0.55 }, g.label, {
						size: 26,
						font: 'sans',
						color: INK.text,
						valign: 'middle'
					})
				]),
				text(
					{ x: 7.6, y: 6.3, w: 5, h: 0.5 },
					[
						...sourceRuns(share),
						...(muslims.source.key === share.source.key
							? []
							: [{ text: '; ' }, { text: muslims.source.title, link: muslims.source.url }]),
						{ text: ', 2020' }
					],
					SMALL
				)
			],
			notes: [sourceNote(share), sourceNote(muslims)].join('\n')
		}
	];
}

/** Dates down the side, each with what happened and its source. */
export const dateSlides = (
	heading: string,
	dates: Pick<Line, 'label' | 'text' | 'source'>[]
): Slide[] =>
	dates.length
		? inGroups(dates, 5).map((lines) => ({
				title: heading,
				parts: [
					text({ x: MARGIN, y: 0.6, w: INNER, h: 0.9 }, heading, HEADING),
					...lines.flatMap((line, i) => {
						const y = 1.75 + i * 1.05;
						return [
							rect({ x: MARGIN, y: y - 0.1, w: INNER, h: 0.012 }, INK.gold),
							text({ x: MARGIN, y, w: 2, h: 0.45 }, line.label, {
								size: 22,
								font: 'display',
								bold: true,
								color: INK.ochre
							}),
							text({ x: 2.95, y, w: 7.4, h: 0.85 }, line.text, {
								size: 20,
								font: 'sans',
								color: INK.text
							}),
							text({ x: 10.6, y: y + 0.06, w: 2, h: 0.75 }, sourceRuns(line), SMALL)
						];
					})
				],
				notes: lines.map((x) => `${x.label}: ${x.text} ${sourceNote(x)}`).join('\n')
			}))
		: [];

const factSlide = (country: Country, { fact, photo }: Moment): Slide => ({
	title: fact.text,
	parts: [
		photoPart(country.slug, photo, { x: 0, y: 0, w: SIDE, h: HEIGHT }),
		text({ ...WORDS, y: 0.75, h: 0.4 }, country.name, EYEBROW),
		text({ ...WORDS, y: 1.3, h: 4.3 }, fact.text, {
			size: 34,
			font: 'display',
			color: INK.text,
			valign: 'middle'
		}),
		text({ ...WORDS, y: 5.85, h: 0.4 }, sourceRuns(fact), { ...SMALL, size: 14 }),
		text({ ...WORDS, y: 6.6, h: 0.45 }, creditRuns(photo), SMALL)
	],
	notes: `${fact.text}\n${sourceNote(fact)}`
});

function praySlides(country: Country): Slide[] {
	// The prayers that go with the facts already shown, or the first few of the week.
	const chosen = new Set(country.moments.map((x) => x.prayer.weekday));
	const prayers = country.prayers.filter((p) => !chosen.size || chosen.has(p.weekday)).slice(0, 4);
	if (!prayers.length) return [];
	const heading = m.pray_today_for({ name: country.name });
	const w = (INNER - 0.4) / 2;
	return [
		{
			title: heading,
			parts: [
				text({ x: MARGIN, y: 0.6, w: INNER, h: 0.9 }, heading, HEADING),
				...prayers.flatMap((prayer, i) => {
					const x = MARGIN + (i % 2) * (w + 0.4);
					const y = 1.8 + Math.floor(i / 2) * 2.6;
					const inner = { x: x + 0.3, w: w - 0.6 };
					return [
						rect({ x, y, w, h: 2.3 }, INK.soft),
						text({ ...inner, y: y + 0.22, h: 0.45 }, prayer.title, {
							size: 21,
							font: 'display',
							bold: true,
							color: INK.accent
						}),
						text({ ...inner, y: y + 0.75, h: 1.4 }, prayer.text, {
							size: 19,
							font: 'sans',
							color: INK.text
						})
					];
				})
			],
			notes: country.prayers.map((p) => `${p.title}: ${p.text}`).join('\n')
		}
	];
}

export const sourceSlides = (all: Source[]): Slide[] =>
	inGroups(all, 16).map((sources) => {
		const rows = Math.ceil(sources.length / 2);
		const w = (INNER - 0.5) / 2;
		return {
			title: m.sources(),
			parts: [
				text({ x: MARGIN, y: 0.6, w: INNER, h: 0.9 }, m.sources(), HEADING),
				...sources.map((source, i) =>
					text(
						{
							x: MARGIN + Math.floor(i / rows) * (w + 0.5),
							y: 1.7 + (i % rows) * 0.6,
							w,
							h: 0.5
						},
						[{ text: `${source.publisher}: ${source.title}`, link: source.url }],
						{ ...SMALL, size: 12, color: INK.text }
					)
				),
				text({ x: MARGIN, y: 6.75, w: INNER, h: 0.3 }, m.sources_note(), SMALL)
			],
			notes: sources.map((s) => `${s.publisher}, ${s.title}, ${s.url}`).join('\n')
		};
	});

/** The slides of a country's pack: enough for a ten-minute talk. */
export const packSlides = (country: Country): Slide[] => [
	titleSlide(country),
	numbersSlide(country),
	...hundredSlide(country),
	...dateSlides(m.history(), country.history),
	...country.moments.map((moment) => factSlide(country, moment)),
	...praySlides(country),
	...sourceSlides(
		sourcesOf(
			keyNumbers(country.figures),
			hundred(country) ?? [],
			country.history,
			country.moments.map((moment) => moment.fact)
		)
	)
];

/** What to say while the mission moment is on the screen: about half a minute. */
export const momentWords = (name: string, { fact, prayer }: Moment) =>
	`${m.moment_say_open({ name })} ${fact.text}\n\n${m.moment_say_pray()} ${prayer.text}`;

/** One slide that stands alone in a service: a fact about a country, and how to pray. */
export function momentSlide(slug: string, name: string, moment: Moment): Slide {
	const { fact, prayer, photo } = moment;
	const heading = m.pray_today_for({ name });
	return {
		title: `${heading}. ${fact.text} ${prayer.title}: ${prayer.text}`,
		parts: [
			photoPart(slug, photo, { x: 0, y: 0, w: SIDE, h: HEIGHT }),
			text({ ...WORDS, y: 0.55, h: 0.8 }, heading, { ...HEADING, size: 38 }),
			text({ ...WORDS, y: 1.5, h: 1.95 }, fact.text, {
				size: 26,
				font: 'sans',
				color: INK.text
			}),
			text({ ...WORDS, y: 3.5, h: 0.3 }, sourceRuns(fact), SMALL),
			rect({ x: WORDS.x, y: 4, w: 1, h: 0.04 }, INK.gold),
			text({ ...WORDS, y: 4.2, h: 0.5 }, prayer.title, {
				size: 24,
				font: 'display',
				bold: true,
				color: INK.accent
			}),
			text({ ...WORDS, y: 4.75, h: 1.6 }, prayer.text, {
				size: 24,
				font: 'sans',
				color: INK.text
			}),
			text(
				{ ...WORDS, y: 6.65, h: 0.45 },
				[
					{ text: SITE_HOST, link: `https://${SITE_HOST}${localizeHref('/')}` },
					{ text: '  |  ' },
					...creditRuns(photo)
				],
				SMALL
			)
		],
		notes: `${momentWords(name, moment)}\n\n${sourceNote(fact)}\n${runsText(creditRuns(photo))}`
	};
}
