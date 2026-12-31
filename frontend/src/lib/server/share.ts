import { create, type Font } from 'fontkit';
import sharp from 'sharp';
import latin from '@fontsource-variable/hanken-grotesk/files/hanken-grotesk-latin-wght-normal.woff2?url';
import latinExt from '@fontsource-variable/hanken-grotesk/files/hanken-grotesk-latin-ext-wght-normal.woff2?url';
import vietnamese from '@fontsource-variable/hanken-grotesk/files/hanken-grotesk-vietnamese-wght-normal.woff2?url';
import { read } from '$app/server';

/** The picture a messaging app shows for a shared link, in pixels. */
const W = 1200;
const H = 630;
/** The strip under the photo, for our name and the photo's credit. */
const FOOT = 64;
const EDGE = 28;
const LOGO = { w: 263, h: 36 };
const PAPER = '#faf5ec';
const INK = '#5f5446';
/** The credit's size, and the smallest it may shrink to when it is long. */
const SIZE = 21;
const SMALLEST = 14;
/** A photo narrower than this, for its height, would lose too much if it filled the width. */
const TALL = 1.2;

// One picture at a time, and none kept: the server has little memory.
sharp.cache(false);
sharp.concurrency(1);
let last: Promise<unknown> = Promise.resolve();

let fonts: Promise<Font[]> | undefined;
const loadFonts = () =>
	(fonts ??= Promise.all(
		[latin, latinExt, vietnamese].map(
			async (file) => create(Buffer.from(await read(file).arrayBuffer())) as Font
		)
	));

/**
 * Words as shapes, because the server may have no fonts of its own. Null when our fonts lack a
 * letter: a photo's credit is never shown with a gap in it.
 */
async function outline(words: string) {
	const all = await loadFonts();
	let x = 0;
	let shapes = '';
	for (const letter of words.normalize('NFC')) {
		const code = letter.codePointAt(0)!;
		const font = all.find((f) => f.hasGlyphForCodePoint(code));
		if (!font) return null;
		const glyph = font.glyphForCodePoint(code);
		shapes += `<path transform="translate(${x} 0)" d="${glyph.path.toSVG()}"/>`;
		x += glyph.advanceWidth;
	}
	return { shapes, width: x / all[0].unitsPerEm, em: all[0].unitsPerEm };
}

export interface SharePhoto {
	/** What to keep in view, as a CSS object-position: "50% 15%". */
	focus: string;
	/** Who to thank, and for what: "Photo: Ann, CC BY 4.0". */
	words: string;
}

/** The part of a photo that fills a frame, placed as the CSS object-position would place it. */
function crop(photo: { width: number; height: number }, w: number, h: number, focus: string) {
	const [across, down] = focus.split(' ').map((part) => parseFloat(part) / 100);
	const scale = Math.min(photo.width / w, photo.height / h);
	const width = Math.min(photo.width, Math.round(w * scale));
	const height = Math.min(photo.height, Math.round(h * scale));
	return {
		width,
		height,
		left: Math.round((photo.width - width) * (across || 0)),
		top: Math.round((photo.height - height) * (down || 0))
	};
}

async function draw(photo: Buffer, logo: Buffer, { focus, words }: SharePhoto) {
	const line = await outline(words);
	const { width, height } = await sharp(photo).metadata();
	if (!line) return null;
	const tall = width / height < TALL;
	const frame = tall
		? { w: Math.round(Math.max(420, Math.min(700, (H - FOOT) * (width / height)))), h: H - FOOT }
		: { w: W, h: H - FOOT };
	// A tall photo stands at one side, with our name beside it.
	const room = tall ? W - 2 * EDGE : W - LOGO.w - 3 * EDGE;
	const size = Math.min(SIZE, room / line.width);
	if (size < SMALLEST) return null;
	const scale = size / line.em;
	const x = tall ? EDGE : W - EDGE - line.width * size;
	const credit = `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${FOOT}"><g fill="${INK}" transform="translate(${x} ${FOOT / 2 + size * 0.35}) scale(${scale} ${-scale})">${line.shapes}</g></svg>`;
	const name = tall ? { w: Math.min(560, W - frame.w - 2 * EDGE), h: 0 } : { w: LOGO.w, h: LOGO.h };
	name.h = Math.round((name.w * LOGO.h) / LOGO.w);
	const [shown, brand] = await Promise.all([
		sharp(photo)
			.extract(crop({ width, height }, frame.w, frame.h, focus))
			.resize(frame.w, frame.h)
			.toBuffer(),
		sharp(logo).resize({ width: name.w }).toBuffer()
	]);
	return sharp({ create: { width: W, height: H, channels: 3, background: PAPER } })
		.composite([
			{ input: shown, left: 0, top: 0 },
			{
				input: brand,
				left: tall ? Math.round(frame.w + (W - frame.w - name.w) / 2) : EDGE,
				top: Math.round(tall ? (frame.h - name.h) / 2 : H - FOOT / 2 - name.h / 2)
			},
			{ input: Buffer.from(credit), left: 0, top: H - FOOT }
		])
		.jpeg({ quality: 82, mozjpeg: true })
		.toBuffer();
}

/** A photo with our name and its credit, or null when we can't write the credit in full. */
export function sharePicture(photo: Buffer, logo: Buffer, about: SharePhoto) {
	const next = last.then(() => draw(photo, logo, about));
	last = next.catch(() => {});
	return next;
}
