import map from '#lib/map.json';
import { m } from '#lib/paraglide/messages.js';
import { SITE_HOST } from '#lib/site.ts';
import type { Named } from '#lib/types.ts';
import { loadFonts } from './canvas.ts';
import { INK, SITE_FONT, wrap } from './slide.ts';

const [WIDTH, HEIGHT, MARGIN] = [1920, 1080, 70];
const LAND = '#e8dfcf';

/** The church's map as a picture, the shape of a slide, with the names of its countries. */
export async function churchMapPicture(title: string, chosen: Named[]): Promise<Blob> {
	await loadFonts([title, ...chosen.map(({ name }) => name)].join(' '));
	const canvas = document.createElement('canvas');
	[canvas.width, canvas.height] = [WIDTH, HEIGHT];
	const context = canvas.getContext('2d')!;
	context.fillStyle = INK.paper;
	context.fillRect(0, 0, WIDTH, HEIGHT);

	const write = (text: string, x: number, y: number, size: number, color: string, font: string) => {
		context.font = `600 ${size}px ${font}`;
		context.fillStyle = color;
		context.fillText(text, x, y);
	};
	context.textBaseline = 'top';
	context.textAlign = 'center';
	let size = 64;
	const room = WIDTH - 2 * MARGIN;
	do context.font = `600 ${size}px ${SITE_FONT.display}`;
	while (context.measureText(title).width > room && --size > 24);
	write(title, WIDTH / 2, MARGIN - 20, size, INK.text, SITE_FONT.display);

	// The names go under the map, smaller the more there are.
	const names = chosen.map(({ name }) => name).join('  ·  ');
	let lines: string[];
	let small = 34;
	do {
		context.font = `600 ${small}px ${SITE_FONT.sans}`;
		lines = wrap(context, names, room);
	} while (lines.length * small * 1.35 > 190 && --small > 11);
	lines.forEach((line, i) =>
		write(line, WIDTH / 2, 850 + i * small * 1.35, small, INK.text, SITE_FONT.sans)
	);
	write(SITE_HOST, WIDTH / 2, HEIGHT - 34, 20, INK.muted, SITE_FONT.sans);

	const [, , w, h] = map.world;
	const scale = Math.min(room / w, 690 / h);
	context.save();
	context.translate((WIDTH - w * scale) / 2, 140);
	context.scale(scale, scale);
	context.lineJoin = context.lineCap = 'round';
	context.strokeStyle = INK.paper;
	context.lineWidth = 1 / scale;
	const draw = (d: string, color: string) => {
		const path = new Path2D(d);
		context.fillStyle = color;
		context.fill(path);
		context.stroke(path);
	};
	draw(map.rest, LAND);
	const marked = new Set(chosen.map(({ slug }) => slug));
	const shapes = Object.entries(map.countries);
	for (const [slug, shape] of shapes) if (!marked.has(slug)) draw(shape.d, LAND);
	for (const [slug, shape] of shapes) {
		if (!marked.has(slug)) continue;
		draw(shape.d, INK.christian);
		if (!shape.small) continue;
		context.beginPath();
		context.arc(shape.x, shape.y, 7 / scale, 0, 2 * Math.PI);
		context.fill();
	}
	context.restore();
	return new Promise((resolve, reject) =>
		canvas.toBlob((blob) => (blob ? resolve(blob) : reject(new Error('No picture'))), 'image/png')
	);
}
