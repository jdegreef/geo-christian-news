import { PROJECTED } from '#lib/measures.ts';
import type { YearPoint } from '#lib/types.ts';

/** One line on a chart. `color` is its place among the line colours, or 0 for the whole world. */
export interface ChartLine {
	name: string;
	color: number;
	points: YearPoint[];
}
interface Room {
	width: number;
	height: number;
	/** Kept clear for the figures down the side and the last figure of each line. */
	start: number;
	end: number;
	top: number;
	bottom: number;
}

/** Round numbers that cover `from` to `to` in about four steps. */
function ticks(from: number, to: number): number[] {
	const rough = (to - from) / 4 || 1;
	const power = 10 ** Math.floor(Math.log10(rough));
	const step = [1, 2, 2.5, 5, 10].map((n) => n * power).find((n) => n >= rough)!;
	const first = Math.floor(from / step);
	const last = Math.ceil(to / step);
	return Array.from({ length: last - first + 1 }, (_, i) => (first + i) * step);
}

/** Where everything on a line chart goes. The page and the picture to download both use it. */
export function plan(lines: ChartLine[], room: Room, lifted = false, apart = 16) {
	const points = lines.flatMap((line) => line.points);
	const years = points.map((p) => p.year);
	const values = points.map((p) => p.value ?? 0);
	const [from, to] = [Math.min(...years), Math.max(...years)];
	const marks = ticks(lifted ? Math.min(...values) : 0, Math.max(...values, 0.1));
	const [low, high] = [marks[0], marks.at(-1)!];
	const right = room.width - room.end;
	const foot = room.height - room.bottom;
	const x = (year: number) =>
		from === to
			? (room.start + right) / 2
			: room.start + ((year - from) / (to - from)) * (right - room.start);
	const y = (value: number | null) =>
		foot - (((value ?? 0) - low) / (high - low)) * (foot - room.top);

	// About one year for every 80 pixels: round ones, and always the last.
	const all = [...new Set(years)].sort((a, b) => a - b);
	const few = Math.max(2, Math.floor((right - room.start) / 80));
	const gap = [1, 2, 5, 10, 20, 50].find((n) => (to - from) / n <= few) ?? 50;
	const shown =
		all.length <= Math.min(few, 4)
			? all
			: [
					...Array.from({ length: to - from }, (_, i) => from + i).filter(
						(year) => year % gap === 0 && to - year > gap / 2
					),
					to
				];

	const path = (some: YearPoint[]) =>
		some.map((p, i) => `${i ? 'L' : 'M'}${x(p.year).toFixed(1)} ${y(p.value).toFixed(1)}`).join('');
	// The last figures, moved apart where they would cover each other.
	const ends = lines
		.map((line, i) => ({ i, point: line.points.at(-1)!, y: y(line.points.at(-1)!.value) }))
		.sort((a, b) => a.y - b.y);
	for (let i = 1; i < ends.length; i++) ends[i].y = Math.max(ends[i].y, ends[i - 1].y + apart);
	const over = (ends.at(-1)?.y ?? 0) - foot;
	if (over > 0) {
		ends.at(-1)!.y -= over;
		for (let i = ends.length - 2; i >= 0; i--)
			ends[i].y = Math.min(ends[i].y, ends[i + 1].y - apart);
	}

	return {
		x,
		y,
		foot,
		right,
		years: all,
		marks: marks.map((value) => ({ value, y: y(value) })),
		shown: shown.map((year) => ({ year, x: x(year) })),
		lines: lines.map((line, i) => {
			const split = line.points.findIndex((p) => p.year >= PROJECTED);
			const known = split < 0 ? line.points : line.points.slice(0, split);
			return {
				...line,
				path: path(known),
				ahead: split < 0 ? '' : path(line.points.slice(Math.max(0, split - 1))),
				// With few figures, a dot shows where each one is.
				dots: line.points.length <= 15 ? line.points : line.points.slice(-1),
				end: ends.find((end) => end.i === i)!
			};
		})
	};
}
