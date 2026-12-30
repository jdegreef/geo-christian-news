import type { Choice } from '#lib/builder.ts';
import type { ChartLine } from '#lib/chart.ts';
import { latest, MEASURES, PROJECTED } from '#lib/measures.ts';
import { m } from '#lib/paraglide/messages.js';
import type { ChartData } from '#lib/types.ts';

/** What a reader's chart shows, for the page, the picture and the table alike. */
export function drawn({ view }: Choice, { measure, series }: ChartData) {
	const { name, show, lifted, open } = MEASURES[measure];
	const places = series.map((place) => ({
		...place,
		name: place.slug === 'world' ? m.map_world() : place.name
	}));
	let color = 0;
	const lines: ChartLine[] = places.map((place) => ({
		name: place.name,
		color: place.slug === 'world' ? 0 : ++color,
		points: place.points
	}));
	const rows = places
		.flatMap((place) => {
			const point = latest(place.points);
			return point ? [{ ...place, value: point.value, note: String(point.year) }] : [];
		})
		.sort((a, b) => (b.value ?? 0) - (a.value ?? 0));
	/** Some figures are for one year only, so there is no line to draw. */
	const canTime = lines.some((line) => line.points.length > 1);
	const time = canTime && view === 'time';
	/** What a reader must know before using the figures. */
	const note =
		measure === 'pressure'
			? m.note_pressure()
			: time && lines.some((line) => line.points.some((p) => p.year >= PROJECTED))
				? m.charts_projection()
				: undefined;
	return {
		title: name(),
		note,
		show,
		lifted,
		open,
		lines,
		rows,
		canTime,
		time
	};
}
export type Drawn = ReturnType<typeof drawn>;
