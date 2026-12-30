/**
 * A slide as plain data. `canvas.ts` draws it as a picture and `powerpoint.ts` writes it as
 * editable PowerPoint, so what a reader sees on the page is what they download.
 * Sizes are inches, on a 13.333 by 7.5 slide unless it has its own `size`; type is in points.
 */
export const WIDTH = 13.333;
export const HEIGHT = 7.5;

/** The light theme of app.css, which a slide always wears. */
export const INK = {
	paper: '#faf6ef',
	text: '#221c15',
	muted: '#6e6358',
	accent: '#3f3d9a',
	soft: '#ecebf7',
	gold: '#b07d22',
	ochre: '#7d5512',
	onPhoto: '#f8f1e4',
	christian: '#8b89c0',
	muslim: '#9cc4ad',
	other: '#e6d3a8'
};

export interface Box {
	x: number;
	y: number;
	w: number;
	h: number;
}
export interface Run {
	text: string;
	link?: string;
}
export interface TextPart extends Box {
	kind: 'text';
	runs: Run[];
	/** The largest size to use. A longer text is made smaller until it fits its box. */
	size: number;
	color: string;
	font: 'display' | 'sans';
	bold?: boolean;
	align?: 'left' | 'center';
	valign?: 'top' | 'middle' | 'bottom';
}
export interface PhotoPart extends Box {
	kind: 'photo';
	src: string;
	/** What to keep in view, as a CSS object-position. */
	focus: string;
	alt: string;
	/** Darken the lower part, for words over it. */
	shade?: boolean;
}
export interface RectPart extends Box {
	kind: 'rect';
	fill: string;
	/** Rounded corners, in inches. Only pictures have them. */
	radius?: number;
}
/** Drawn shapes, such as a map. Only pictures have them: PowerPoint leaves them out. */
export interface DrawingPart extends Box {
	kind: 'drawing';
	/** What part of the drawing the box shows, in the drawing's own units, as an SVG viewBox. */
	view: Box;
	paths: { d: string; fill: string }[];
	/** The colour of the thin line between shapes. */
	line: string;
	/** A ring around a place too small to find, in the drawing's units. */
	ring?: { x: number; y: number; color: string };
}
export type Part = TextPart | PhotoPart | RectPart | DrawingPart;

export interface Slide {
	/** Inches, for a picture of another shape. A slide in a deck leaves this out. */
	size?: { w: number; h: number };
	/** What the slide says, for a blind reader. */
	title: string;
	parts: Part[];
	/** Speaker notes. */
	notes: string;
}

/** Georgia and Arial are on nearly every computer; the site's own typefaces are not. */
export const OFFICE_FONT = { display: 'Georgia', sans: 'Arial' };
export const SITE_FONT = {
	display: "'Fraunces Variable', Georgia, serif",
	sans: "'Hanken Grotesk Variable', Arial, sans-serif"
};
export const LINE_HEIGHT = 1.25;
const POINTS = 72;

export const plain = (part: TextPart) => part.runs.map((run) => run.text).join('');

export const fontOf = (part: TextPart, family: string, size: number) =>
	`${part.bold ? 600 : 400} ${size}px ${family}`;

/** The lines a text breaks into at the font now set on `context`. */
export function wrap(context: CanvasRenderingContext2D, text: string, width: number): string[] {
	const lines: string[] = [];
	let line = '';
	for (const word of text.split(' ')) {
		const longer = line ? `${line} ${word}` : word;
		if (line && context.measureText(longer).width > width) {
			lines.push(line);
			line = word;
		} else line = longer;
	}
	return [...lines, line];
}

/** The size in points at which the text fits, in both the site's typeface and PowerPoint's. */
export function fittedSize(context: CanvasRenderingContext2D, part: TextPart): number {
	// PowerPoint breaks lines a little differently, and a computer without Georgia uses a
	// wider typeface, so leave some room.
	const width = part.w * POINTS * (part.font === 'display' ? 0.86 : 0.95);
	const fits = (size: number) =>
		[SITE_FONT, OFFICE_FONT].every((fonts) => {
			context.font = fontOf(part, fonts[part.font], size);
			const lines = wrap(context, plain(part), width);
			return (
				lines.length * size * LINE_HEIGHT <= part.h * POINTS &&
				lines.every((line) => context.measureText(line).width <= width)
			);
		});
	let size = part.size;
	while (size > 8 && !fits(size)) size -= 1;
	return size;
}

/** The part of a photo that fills the box, as CSS `object-fit: cover` would choose it. */
export function crop(photo: { width: number; height: number }, box: Box, focus: string) {
	const [across, down] = focus.split(' ').map((n) => parseFloat(n) / 100);
	const scale = Math.min(photo.width / box.w, photo.height / box.h);
	const w = box.w * scale;
	const h = box.h * scale;
	return { x: (photo.width - w) * across, y: (photo.height - h) * down, w, h };
}
