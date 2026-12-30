import { plan } from '#lib/chart.ts';
import type { Drawn } from '#lib/drawn.ts';
import { m } from '#lib/paraglide/messages.js';
import { SITE_HOST } from '#lib/site.ts';
import type { Source } from '#lib/types.ts';
import { loadFonts } from './canvas.ts';
import { INK, SITE_FONT, wrap } from './slide.ts';

const [WIDTH, HEIGHT, MARGIN] = [1920, 1080, 90];
/** The light line colours of app.css, the world first. */
const LINES = ['#8f8474', '#4f4bb0', '#c07a12', '#1f9a8a', '#9c3060', '#6a9a1f'];

/** A reader's chart as a picture, the shape of a slide, with its source. */
export async function chartPicture(chart: Drawn, sources: Source[]): Promise<Blob> {
	await loadFonts();
	const canvas = document.createElement('canvas');
	[canvas.width, canvas.height] = [WIDTH, HEIGHT];
	const context = canvas.getContext('2d')!;
	context.fillStyle = INK.paper;
	context.fillRect(0, 0, WIDTH, HEIGHT);
	context.textBaseline = 'middle';

	const write = (
		text: string,
		x: number,
		y: number,
		{ size = 28, color = INK.text, bold = false, align = 'left' as CanvasTextAlign } = {}
	) => {
		context.font = `${bold ? 600 : 400} ${size}px ${SITE_FONT.sans}`;
		context.fillStyle = color;
		context.textAlign = align;
		context.fillText(text, x, y);
	};
	const room = WIDTH - 2 * MARGIN;
	let size = 60;
	do context.font = `600 ${size}px ${SITE_FONT.display}`;
	while (context.measureText(chart.title).width > room && --size > 24);
	context.fillStyle = INK.text;
	context.fillText(chart.title, MARGIN, 100);

	if (chart.time) {
		// The names of the lines, on a second row where they need one.
		let [x, y] = [MARGIN, 185];
		for (const line of chart.lines) {
			context.font = `400 28px ${SITE_FONT.sans}`;
			const wide = context.measureText(line.name).width;
			if (x > MARGIN && x + 50 + wide > WIDTH - MARGIN) [x, y] = [MARGIN, y + 44];
			context.fillStyle = LINES[line.color];
			context.fillRect(x, y - 3, 36, 6);
			write(line.name, x + 50, y);
			x += 50 + wide + 50;
		}
		const top = y + 50;
		const at = plan(
			chart.lines,
			{ width: WIDTH, height: 930, start: MARGIN + 90, end: MARGIN + 100, top, bottom: 50 },
			chart.lifted,
			34
		);
		context.lineWidth = 2;
		context.strokeStyle = '#e2d8c7';
		for (const mark of at.marks) {
			context.beginPath();
			context.moveTo(MARGIN + 90, mark.y);
			context.lineTo(at.right, mark.y);
			context.stroke();
			write(chart.show(mark.value), MARGIN + 74, mark.y, {
				size: 24,
				color: INK.muted,
				align: 'right'
			});
		}
		for (const { year, x } of at.shown)
			write(String(year), x, 915, { size: 24, color: INK.muted, align: 'center' });
		context.lineJoin = context.lineCap = 'round';
		context.lineWidth = 5;
		for (const line of at.lines) {
			context.strokeStyle = context.fillStyle = LINES[line.color];
			context.stroke(new Path2D(line.path));
			context.setLineDash([4, 14]);
			if (line.ahead) context.stroke(new Path2D(line.ahead));
			context.setLineDash([]);
			for (const dot of line.dots) {
				context.beginPath();
				context.arc(at.x(dot.year), at.y(dot.value), 8, 0, 2 * Math.PI);
				context.fill();
			}
			write(chart.show(line.end.point.value), at.right + 20, line.end.y, { bold: true });
		}
	} else {
		const most = Math.max(...chart.rows.map((row) => row.value ?? 0)) || 1;
		const step = Math.min(130, 740 / chart.rows.length);
		chart.rows.forEach((row, i) => {
			const y = 200 + i * step;
			write(row.name, MARGIN, y, { size: 32, bold: true });
			write(`${chart.show(row.value)}  (${row.note})`, WIDTH - MARGIN, y, {
				size: 32,
				align: 'right'
			});
			context.fillStyle = row.slug === 'world' ? LINES[0] : INK.christian;
			context.fillRect(MARGIN, y + 28, Math.max(4, ((row.value ?? 0) / most) * room), 28);
		});
	}

	const credit = `${chart.note ? `${chart.note} ` : ''}${m.source()} ${sources.map((s) => `${s.publisher}, ${s.title}`).join('; ')}`;
	context.font = `400 22px ${SITE_FONT.sans}`;
	wrap(context, credit, room - 260)
		.slice(0, 4)
		.forEach((line, i) => write(line, MARGIN, 965 + i * 28, { size: 22, color: INK.muted }));
	write(SITE_HOST, WIDTH - MARGIN, 975, { size: 24, bold: true, color: INK.muted, align: 'right' });
	return new Promise((resolve, reject) =>
		canvas.toBlob((blob) => (blob ? resolve(blob) : reject(new Error('No picture'))), 'image/png')
	);
}
