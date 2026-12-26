import type { Line, Photo } from '#lib/types.ts';
import { creditRuns, photoPart, text } from './pack.ts';
import { INK, type Box, type Part, type Slide } from './slide.ts';
import { m } from '#lib/paraglide/messages.js';
import { SITE_HOST } from '#lib/site.ts';

/**
 * The shapes a fact can be shared in, in pixels. `photo` is the room for the photo, `words`
 * for everything else, and `alone` for the words of a picture with no photo. A story keeps its foot empty, where the apps lay their buttons.
 */
export const SHAPES = {
	square: {
		w: 1080,
		h: 1080,
		photo: { x: 0, y: 0, w: 1080, h: 500 },
		words: { x: 64, y: 540, w: 952, h: 500 },
		alone: { x: 80, y: 80, w: 920, h: 920 }
	},
	story: {
		w: 1080,
		h: 1920,
		photo: { x: 0, y: 0, w: 1080, h: 960 },
		words: { x: 80, y: 1030, w: 920, h: 640 },
		alone: { x: 80, y: 270, w: 920, h: 1400 }
	},
	wide: {
		w: 1200,
		h: 675,
		photo: { x: 0, y: 0, w: 480, h: 675 },
		words: { x: 530, y: 44, w: 620, h: 591 },
		alone: { x: 80, y: 60, w: 1040, h: 555 }
	}
};
export type Shape = keyof typeof SHAPES;

const LOGO = { src: '/logo/logo-one-line-on-light.png', ratio: 876 / 120 };

/** A slide is measured in inches of 72 points, so at 72 pixels an inch a point is a pixel. */
const inches = ({ x, y, w, h }: Box): Box => ({ x: x / 72, y: y / 72, w: w / 72, h: h / 72 });

/** One fact as a picture that can stand alone: its country, its source, our name and the photo's credit. */
export function factCard(
	slug: string,
	name: string,
	fact: Line,
	photo: Photo | undefined,
	shape: Shape
): Slide {
	const { w, h, photo: frame, words, alone } = SHAPES[shape];
	const room = photo ? words : alone;
	const foot = room.y + room.h;
	const credit = photo ? 52 : 0;
	const logo = { x: room.x, y: foot - credit - 58, w: 40 * LOGO.ratio, h: 40 };
	const source = { x: room.x, y: logo.y - 90, w: room.w, h: 68 };
	const small = { font: 'sans', color: INK.muted } as const;
	const parts: Part[] = [
		...(photo ? [photoPart(slug, photo, inches(frame))] : []),
		text(inches({ ...room, h: 40 }), name, {
			size: 28,
			font: 'sans',
			bold: true,
			color: INK.accent
		}),
		text(inches({ ...room, y: room.y + 48, h: source.y - room.y - 64 }), fact.text, {
			size: photo ? 60 : 84,
			font: 'display',
			color: INK.text,
			valign: 'middle'
		}),
		text(inches(source), `${m.source()}: ${fact.source.publisher}, ${fact.source.title}`, {
			...small,
			size: 26,
			valign: 'bottom'
		}),
		{ kind: 'photo', ...inches(logo), src: LOGO.src, focus: '50% 50%', alt: m.site_name() },
		text(inches({ x: logo.x + logo.w + 28, y: logo.y, w: 230, h: 40 }), SITE_HOST, {
			...small,
			size: 24,
			valign: 'middle'
		}),
		...(photo
			? [
					text(inches({ ...room, y: foot - credit, h: credit }), creditRuns(photo), {
						...small,
						size: 20,
						valign: 'bottom'
					})
				]
			: [])
	];
	return { size: { w: w / 72, h: h / 72 }, title: fact.text, parts, notes: '' };
}
