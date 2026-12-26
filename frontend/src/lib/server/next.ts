import map from '#lib/map.json';
import { unproject } from '#lib/project.ts';
import type { CountryCard } from '#lib/types.ts';

const radians = (degrees: number) => (degrees * Math.PI) / 180;

/** Kilometres between the middles of two countries, or Infinity if one is not on the map. */
function distance(from: string, to: string) {
	const shapes: Record<string, { x: number; y: number } | undefined> = map.countries;
	const [a, b] = [shapes[from], shapes[to]].map((s) => s && unproject(s.x, s.y));
	if (!a || !b) return Infinity;
	const h =
		Math.sin(radians(b.latitude - a.latitude) / 2) ** 2 +
		Math.cos(radians(a.latitude)) *
			Math.cos(radians(b.latitude)) *
			Math.sin(radians(b.longitude - a.longitude) / 2) ** 2;
	return 2 * 6371 * Math.asin(Math.sqrt(h));
}

/** Where a reader can go from a country: the next one in the list, and the three nearest. */
export function whereNext(slug: string, countries: CountryCard[]) {
	const at = countries.findIndex((c) => c.slug === slug);
	const others = countries.filter((c) => c.slug !== slug);
	return {
		// After the last country comes the first again.
		next: others.length ? countries[(at + 1) % countries.length] : null,
		nearest: others
			.map((c) => ({ ...c, away: distance(slug, c.slug) }))
			.sort((a, b) => a.away - b.away)
			.slice(0, 3)
	};
}
