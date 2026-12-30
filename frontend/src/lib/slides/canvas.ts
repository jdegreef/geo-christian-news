import {
	HEIGHT,
	INK,
	LINE_HEIGHT,
	SITE_FONT,
	WIDTH,
	crop,
	fittedSize,
	fontOf,
	plain,
	wrap,
	type DrawingPart,
	type PhotoPart,
	type Slide,
	type TextPart
} from './slide.ts';

async function loadImage(src: string) {
	const image = new Image();
	image.src = src;
	await image.decode();
	return image;
}

/** A canvas can't use a web font until the browser has fetched it. A font comes in parts, by
 *  alphabet, so `words` says which of them are needed: "Dzięgielów" takes one more than "Kenya". */
export const loadFonts = (words?: string) =>
	Promise.all(
		Object.values(SITE_FONT).flatMap((family) =>
			[400, 600].map((weight) => document.fonts.load(`${weight} 20px ${family}`, words))
		)
	);

async function drawPhoto(context: CanvasRenderingContext2D, part: PhotoPart) {
	const image = await loadImage(part.src);
	const from = crop({ width: image.naturalWidth, height: image.naturalHeight }, part, part.focus);
	context.drawImage(image, from.x, from.y, from.w, from.h, part.x, part.y, part.w, part.h);
	if (!part.shade) return;
	const shade = context.createLinearGradient(0, part.y + part.h, 0, part.y);
	shade.addColorStop(0, 'rgb(18 14 9 / 0.88)');
	shade.addColorStop(0.4, 'rgb(18 14 9 / 0.6)');
	shade.addColorStop(0.75, 'rgb(18 14 9 / 0)');
	context.fillStyle = shade;
	context.fillRect(part.x, part.y, part.w, part.h);
}

const RAISED = '⁰¹²³⁴⁵⁶⁷⁸⁹';

/** Writes a line, with the small raised numbers of its sources all of one size: the typefaces
 *  have only some of them, and a mixture looks careless. */
function drawLine(context: CanvasRenderingContext2D, words: string, x: number, y: number) {
	if (![...words].some((letter) => RAISED.includes(letter))) {
		context.fillText(words, x, y);
		return;
	}
	const font = context.font;
	const size = parseFloat(font.match(/([\d.]+)px/)![1]);
	const small = font.replace(/[\d.]+px/, `${size * 0.66}px`);
	const pieces = words
		.split(new RegExp(`([${RAISED}]+)`))
		.filter(Boolean)
		.map((piece) => {
			const up = RAISED.includes(piece[0]);
			const letters = up ? [...piece].map((digit) => RAISED.indexOf(digit)).join('') : piece;
			context.font = up ? small : font;
			return { up, letters, width: context.measureText(letters).width };
		});
	const align = context.textAlign;
	if (align === 'center') x -= pieces.reduce((sum, piece) => sum + piece.width, 0) / 2;
	context.textAlign = 'left';
	for (const { up, letters, width } of pieces) {
		context.font = up ? small : font;
		context.fillText(letters, x, up ? y - size * 0.3 : y);
		x += width;
	}
	context.font = font;
	context.textAlign = align;
}

function drawText(context: CanvasRenderingContext2D, part: TextPart) {
	const points = fittedSize(context, part);
	// Inches are the unit here, and a font that small is not drawn well, so scale up to points.
	context.save();
	context.scale(1 / 72, 1 / 72);
	context.font = fontOf(part, SITE_FONT[part.font], points);
	context.fillStyle = part.color;
	context.textAlign = part.align ?? 'left';
	context.textBaseline = 'middle';
	const lines = wrap(context, plain(part), part.w * 72 * 0.95);
	const line = points * LINE_HEIGHT;
	const spare = part.h * 72 - lines.length * line;
	const top = { top: 0, middle: spare / 2, bottom: spare }[part.valign ?? 'top'];
	const x = (part.x + (part.align === 'center' ? part.w / 2 : 0)) * 72;
	lines.forEach((words, i) => {
		drawLine(context, words, x, part.y * 72 + top + (i + 0.5) * line);
	});
	context.restore();
}

/** As much of the drawing as fills the box, like a photo. */
function drawDrawing(context: CanvasRenderingContext2D, part: DrawingPart) {
	const { view, line, ring } = part;
	const scale = Math.max(part.w / view.w, part.h / view.h);
	context.save();
	context.beginPath();
	context.rect(part.x, part.y, part.w, part.h);
	context.clip();
	context.translate(part.x + part.w / 2, part.y + part.h / 2);
	context.scale(scale, scale);
	context.translate(-view.x - view.w / 2, -view.y - view.h / 2);
	context.lineJoin = 'round';
	context.lineWidth = 0.006 / scale;
	context.strokeStyle = line;
	for (const { d, fill } of part.paths) {
		const path = new Path2D(d);
		context.fillStyle = fill;
		context.fill(path);
		context.stroke(path);
	}
	if (ring) {
		context.beginPath();
		context.arc(ring.x, ring.y, 0.13 / scale, 0, 2 * Math.PI);
		context.lineWidth = 0.02 / scale;
		context.strokeStyle = ring.color;
		context.stroke();
	}
	context.restore();
}

/** Draws the slide `width` pixels wide. */
export async function drawSlide(slide: Slide, width: number): Promise<HTMLCanvasElement> {
	await loadFonts(
		' ' + slide.parts.map((part) => (part.kind === 'text' ? plain(part) : '')).join(' ')
	);
	const { w, h } = slide.size ?? { w: WIDTH, h: HEIGHT };
	const canvas = document.createElement('canvas');
	canvas.width = width;
	canvas.height = Math.round((width * h) / w);
	const context = canvas.getContext('2d')!;
	context.scale(width / w, width / w);
	context.fillStyle = INK.paper;
	context.fillRect(0, 0, w, h);
	for (const part of slide.parts) {
		if (part.kind === 'photo') await drawPhoto(context, part);
		else if (part.kind === 'text') drawText(context, part);
		else if (part.kind === 'drawing') drawDrawing(context, part);
		else {
			context.fillStyle = part.fill;
			context.beginPath();
			context.roundRect(part.x, part.y, part.w, part.h, part.radius ?? 0);
			context.fill();
		}
	}
	return canvas;
}

/** One photo, cropped and shaded for its box, as a JPEG that every version of PowerPoint opens. */
export async function photoAsJpeg(part: PhotoPart): Promise<string> {
	const canvas = document.createElement('canvas');
	const scale = 1600 / WIDTH;
	canvas.width = Math.round(part.w * scale);
	canvas.height = Math.round(part.h * scale);
	const context = canvas.getContext('2d')!;
	context.scale(scale, scale);
	await drawPhoto(context, { ...part, x: 0, y: 0 });
	return canvas.toDataURL('image/jpeg', 0.85);
}

/** The slide as a picture. The usual width suits church software that shows pictures. */
export async function slideAsPicture(slide: Slide, width = 1920): Promise<Blob> {
	const canvas = await drawSlide(slide, width);
	return new Promise((resolve, reject) =>
		canvas.toBlob(
			(blob) => (blob ? resolve(blob) : reject(new Error('No picture'))),
			'image/jpeg',
			0.92
		)
	);
}
