import map from '#lib/map.json';
import { percent } from '#lib/numbers.ts';
import { m } from '#lib/paraglide/messages.js';
import { localizeHref } from '#lib/paraglide/runtime.js';
import { SITE_HOST } from '#lib/site.ts';
import type { Country, CountryInfographic, Figure, Line, Source } from '#lib/types.ts';
import { creditRuns, hundred, keyNumbers, photoPart, text } from './pack.ts';
import { INK, type Box, type Part, type Slide } from './slide.ts';

/** A4, in points. */
const PAGE = { w: 595, h: 842 };
const MARGIN = 34;
const INNER = PAGE.w - 2 * MARGIN;
const LAND = '#e8dfcf';
const SMALL = { font: 'sans', color: INK.muted } as const;
const WORDS = { font: 'sans', color: INK.text } as const;

const inches = ({ x, y, w, h }: Box): Box => ({ x: x / 72, y: y / 72, w: w / 72, h: h / 72 });

/** The share of people who are Christian, then and now and as projected. */
export const change = ({ figures }: Country): Figure[] =>
	figures.filter((f) => f.measure === 'christian_share').toSorted((a, b) => a.year - b.year);

/** What a country's one page says, in order. The page also gives it in words. */
export function onePage(country: Country, chosen: CountryInfographic) {
	const pick = (lines: Line[], places: number[]) =>
		places.flatMap((place) => lines.find((line) => line.place === place) ?? []);
	return {
		title: m.pack_church_in({ name: chosen.in_sentence }),
		hundred: m.of_100({ name: chosen.in_sentence }),
		numbers: keyNumbers(country.figures),
		note: country.facts.find((fact) => fact.place === chosen.note),
		people: hundredGroups(country),
		change: change(country),
		history: pick(country.history, chosen.history),
		facts: pick(country.facts, chosen.facts)
	};
}
export type OnePage = ReturnType<typeof onePage>;

function hundredGroups(country: Country) {
	const pair = hundred(country);
	// Without a figure for Muslims there are two groups: Christians and everyone else.
	const share =
		pair?.[0] ?? country.figures.find((f) => f.measure === 'christian_share' && f.year === 2020);
	if (!share || Math.round(share.value) < 1) return undefined;
	const c = Math.round(share.value);
	const u = pair ? Math.round(pair[1].value) : 0;
	const rest = 100 - c - u;
	return {
		sources: [share.source, ...(pair ? [pair[1].source] : [])],
		groups: [
			{ n: c, fill: INK.christian, label: m.christian_n({ n: c }) },
			{ n: u, fill: INK.muslim, label: m.muslim_n({ n: u }) },
			{ n: rest, fill: INK.other, label: m.other_n({ n: rest }) }
		].filter((group) => group.n > 0)
	};
}

export const sourcesOnPage = (page: OnePage): Source[] => [
	...new Map(
		[
			...page.numbers.map((n) => n.source),
			...(page.note ? [page.note.source] : []),
			...(page.people?.sources ?? []),
			...page.change.map((f) => f.source),
			...page.history.map((line) => line.source),
			...page.facts.map((fact) => fact.source)
		].map((source) => [source.key, source])
	).values()
];

/** Countries with a part far from the rest: Alaska's last islands lie at the other edge of our map,
 *  and French Guiana is in South America. Their maps show the mainland, this much of the map wide. */
const MAINLAND: Record<string, number | undefined> = { 'united-states': 4200, france: 1500 };

/** The smallest box around a shape on our map, whose paths use only M, l and z. */
function bounds(d: string): Box {
	const [xs, ys]: [number[], number[]] = [[], []];
	let [x, y] = [0, 0];
	for (const [, command, numbers] of d.matchAll(/([Ml])([^Mlz]*)/g)) {
		const steps = (numbers.match(/-?\d+(\.\d+)?/g) ?? []).map(Number);
		for (let i = 0; i + 1 < steps.length; i += 2) {
			// After the first pair, the pairs of an M are lines too, but ours has only one.
			[x, y] = command === 'M' ? [steps[i], steps[i + 1]] : [x + steps[i], y + steps[i + 1]];
			xs.push(x);
			ys.push(y);
		}
	}
	const [left, top] = [Math.min(...xs), Math.min(...ys)];
	return { x: left, y: top, w: Math.max(...xs) - left, h: Math.max(...ys) - top };
}

const raised = (n: number) => [...String(n)].map((digit) => '⁰¹²³⁴⁵⁶⁷⁸⁹'[Number(digit)]).join('');

/** The church in one country on one page of paper. */
export function infographic(country: Country, page: OnePage): Slide {
	const parts: Part[] = [];
	const add = (box: Box, words: string, style: Parameters<typeof text>[2]) =>
		parts.push(text(inches(box), words, style));
	const block = (box: Box, fill: string, radius = 0) =>
		parts.push({ kind: 'rect', ...inches(box), fill, radius: radius / 72 });
	const heading = (x: number, y: number, w: number, h: number, words: string, size = 13) =>
		add({ x, y, w, h }, words, {
			size,
			font: 'display',
			bold: true,
			color: INK.text,
			valign: 'middle'
		});

	// Small numbers lead to the publishers at the foot. There is no room for every title there,
	// so the page on the site lists them all.
	const publishers = [...new Set(sourcesOnPage(page).map((source) => source.publisher))];
	const ref = (...sources: Source[]) =>
		// A space that holds the number to the last word.
		'\u00a0' +
		[...new Set(sources.map((s) => raised(publishers.indexOf(s.publisher) + 1)))].join('\u2009');

	const lead = country.photos.at(0);
	const top = 184;
	if (lead) {
		parts.push(photoPart(country.slug, lead, inches({ x: 0, y: 0, w: PAGE.w, h: top }), true));
	} else block({ x: 0, y: 0, w: PAGE.w, h: top }, INK.text);
	add({ x: MARGIN, y: 92, w: INNER, h: 52 }, page.title, {
		size: 38,
		font: 'display',
		bold: true,
		color: INK.onPhoto,
		valign: 'bottom'
	});
	add({ x: MARGIN, y: 146, w: INNER, h: 24 }, country.headline, {
		size: 14,
		font: 'sans',
		color: INK.onPhoto,
		valign: 'middle'
	});

	let y = top + 13;
	const gap = 9;
	const tile = (INNER - gap * (page.numbers.length - 1)) / page.numbers.length;
	page.numbers.forEach((n, i) => {
		const x = MARGIN + i * (tile + gap);
		block({ x, y, w: tile, h: 62 }, INK.soft, 6);
		add({ x: x + 6, y: y + 6, w: tile - 12, h: 27 }, n.value, {
			size: 22,
			font: 'display',
			bold: true,
			color: INK.accent,
			align: 'center',
			valign: 'middle'
		});
		add({ x: x + 8, y: y + 33, w: tile - 16, h: 25 }, `${n.label}${ref(n.source)}`, {
			...WORDS,
			size: 9,
			align: 'center'
		});
	});
	y += 62;
	if (page.note) {
		add({ x: MARGIN, y: y + 6, w: INNER, h: 24 }, `${page.note.text}${ref(page.note.source)}`, {
			...WORDS,
			size: 9
		});
		y += 26;
	}
	y += 12;

	// Three pictures side by side: a hundred people, the map, and the share over time.
	const column = { w: 160, gap: (INNER - 3 * 160) / 2 };
	const at = (i: number) => MARGIN + i * (column.w + column.gap);
	const tall = 134;
	const caption = y + 30 + tall + 6;
	if (page.people) {
		const { groups, sources } = page.people;
		heading(at(0), y, column.w, 28, `${page.hundred}${ref(...sources)}`, 12);
		const step = tall / 10;
		groups
			.flatMap((group) => Array<string>(group.n).fill(group.fill))
			.forEach((fill, i) =>
				block(
					{
						x: at(0) + (i % 10) * step,
						y: y + 30 + Math.floor(i / 10) * step,
						w: step - 2,
						h: step - 2
					},
					fill,
					2.5
				)
			);
		groups.forEach((group, i) => {
			const x = at(0) + (i % 2) * 80;
			const line = caption + Math.floor(i / 2) * 13;
			block({ x, y: line + 1.5, w: 8, h: 8 }, group.fill, 2);
			add({ x: x + 12, y: line, w: 68, h: 12 }, group.label, { ...WORDS, size: 9 });
		});
	}

	// The map fills the place of a picture we have no numbers for.
	const left = page.people ? at(1) : at(0);
	const across = (page.change.length ? at(1) : at(2)) + column.w - left;
	heading(left, y, across, 28, m.info_where(), 12);
	const countries = Object.entries(map.countries);
	const own = countries.find(([slug]) => slug === country.slug)?.[1];
	if (own) {
		// The country in the middle, with enough around it to know the part of the world.
		// One too small for the map to draw, such as Singapore, gets a dot.
		const shape = own.d || `M${own.x - 9} ${own.y - 9}l18 0 0 18-18 0z`;
		const box = bounds(shape);
		const mainland = MAINLAND[country.slug];
		const middle = mainland ? own : { x: box.x + box.w / 2, y: box.y + box.h / 2 };
		const w = mainland ?? Math.max(1500, box.w * 1.2, (box.h * 1.2 * column.w) / tall);
		const h = (w * tall) / column.w;
		const wide = (h * across) / tall;
		const view = { x: middle.x - wide / 2, y: middle.y - h / 2, w: wide, h };
		block({ x: left, y: y + 30, w: across, h: tall }, INK.soft);
		parts.push({
			kind: 'drawing',
			...inches({ x: left, y: y + 30, w: across, h: tall }),
			view,
			line: INK.paper,
			paths: [
				{ d: map.rest, fill: LAND },
				...countries
					.filter(([slug]) => slug !== country.slug)
					.map(([, other]) => ({ d: other.d, fill: LAND })),
				{ d: shape, fill: INK.accent }
			],
			ring: Math.max(box.w, box.h) < w / 10 ? { ...middle, color: INK.accent } : undefined
		});
		add({ x: left, y: caption, w: across, h: 13 }, country.region?.name ?? country.name, {
			...SMALL,
			size: 9,
			align: 'center'
		});
	}

	const shares = page.change;
	if (shares.length) {
		heading(
			at(2),
			y,
			column.w,
			28,
			`${m.info_change()}${ref(...shares.map((figure) => figure.source))}`,
			12
		);
		const wide = column.w / shares.length;
		shares.forEach((figure, i) => {
			const x = at(2) + i * wide;
			const high = Math.max(1, ((tall - 16) * figure.value) / 100);
			const foot = y + 30 + tall;
			block({ x: x + 6, y: y + 46, w: wide - 12, h: tall - 16 }, INK.soft, 3);
			block(
				{ x: x + 6, y: foot - high, w: wide - 12, h: high },
				figure.projection ? '#c3c1df' : INK.christian,
				Math.min(3, high / 2)
			);
			add({ x, y: y + 31, w: wide, h: 14 }, percent(figure.value), {
				...WORDS,
				size: 10,
				bold: true,
				align: 'center'
			});
			add({ x, y: caption, w: wide, h: 12 }, String(figure.year), {
				...WORDS,
				size: 9,
				align: 'center'
			});
			if (figure.projection) {
				add({ x: x - 6, y: caption + 11, w: wide + 12, h: 12 }, m.info_projected(), {
					...SMALL,
					size: 8,
					align: 'center'
				});
			}
		});
	}
	y = caption + 34;

	heading(MARGIN, y, INNER, 18, m.info_story());
	y += 23;
	const half = (INNER - 20) / 2;
	const row = page.note ? 48 : 52;
	page.history.forEach((line, i) => {
		// Down the first column, then the second.
		const x = MARGIN + Math.floor(i / 3) * (half + 20);
		const from = y + (i % 3) * row;
		block({ x, y: from + 1, w: 2, h: row - 6 }, INK.gold);
		add({ x: x + 9, y: from, w: half - 9, h: 13 }, line.label, {
			size: 11,
			font: 'display',
			bold: true,
			color: INK.ochre
		});
		add({ x: x + 9, y: from + 13, w: half - 9, h: row - 17 }, `${line.text}${ref(line.source)}`, {
			...WORDS,
			size: 9.5
		});
	});
	y += 3 * row + 5;

	heading(MARGIN, y, INNER, 18, m.info_facts());
	y += 22;
	const third = (INNER - 2 * gap) / 3;
	const room = 72;
	page.facts.forEach((fact, i) => {
		const x = MARGIN + i * (third + gap);
		block({ x, y, w: third, h: room }, '#f1e8d8', 6);
		add({ x: x + 9, y: y + 6, w: third - 18, h: room - 12 }, `${fact.text}${ref(fact.source)}`, {
			...WORDS,
			size: 10,
			valign: 'middle'
		});
	});

	const foot = PAGE.h - 62;
	add(
		{ x: MARGIN, y: foot, w: INNER, h: 20 },
		`${m.sources()}: ${publishers.map((name, i) => `${raised(i + 1)}\u00a0${name}`).join('  ')}`,
		{ ...SMALL, size: 7 }
	);
	parts.push({
		kind: 'photo',
		...inches({ x: MARGIN, y: PAGE.h - 34, w: 117, h: 16 }),
		src: '/logo/logo-one-line-on-light.png',
		focus: '50% 50%',
		alt: m.site_name()
	});
	const address = `${SITE_HOST}${localizeHref(`/countries/${country.slug}/infographic`)}`;
	add({ x: MARGIN + 130, y: PAGE.h - 38, w: INNER - 130, h: 11 }, m.info_more({ address }), {
		...SMALL,
		size: 7.5
	});
	if (lead) {
		parts.push(
			text(inches({ x: MARGIN + 130, y: PAGE.h - 27, w: INNER - 130, h: 18 }), creditRuns(lead), {
				...SMALL,
				size: 7
			})
		);
	}
	return {
		size: { w: PAGE.w / 72, h: PAGE.h / 72 },
		title: page.title,
		parts,
		notes: ''
	};
}
