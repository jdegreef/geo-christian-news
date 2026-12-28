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

/** A canvas can't use a web font until the browser has fetched it. */
export const loadFonts = () =>
	Promise.all(
		Object.values(SITE_FONT).flatMap((family) =>
			[400, 600].map((weight) => document.fonts.load(`${weight} 20px ${family}`))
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
		context.fillText(words, x, part.y * 72 + top + (i + 0.5) * line);
	});
	context.restore();
}

/** Draws the slide `width` pixels wide. */
export async function drawSlide(slide: Slide, width: number): Promise<HTMLCanvasElement> {
	await loadFonts();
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
		else {
			context.fillStyle = part.fill;
			context.fillRect(part.x, part.y, part.w, part.h);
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
