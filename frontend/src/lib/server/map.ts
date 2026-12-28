import map from '#lib/map.json';

type Box = [number, number, number, number];

/** The box around a path of `M x y l dx dy …z` rings, with a little room at each side. */
function boxAround(path: string): Box {
	const xs: number[] = [];
	const ys: number[] = [];
	for (const ring of path.split('z')) {
		const numbers = ring.match(/-?\d+/g)?.map(Number) ?? [];
		let [x, y] = [0, 0];
		for (let i = 0; i < numbers.length; i += 2) {
			x += numbers[i];
			y += numbers[i + 1];
			xs.push(x);
			ys.push(y);
		}
	}
	const [left, top] = [Math.min(...xs), Math.min(...ys)];
	const [width, height] = [Math.max(...xs) - left, Math.max(...ys) - top];
	const room = Math.max(width, height) * 0.03;
	return [left - room, top - room, width + 2 * room, height + 2 * room];
}

/** One country and its part of the world. Kept on the server, so a page carries only its own part. */
export function countryMap(slug: string) {
	const countries: Record<string, { region: string; d: string } | undefined> = map.countries;
	const country = countries[slug];
	if (!country) return null;
	const region = country.region as keyof typeof map.views;
	const others = Object.entries(countries).filter(([s, c]) => s !== slug && c!.region === region);
	return {
		region,
		view: map.views[region] as Box,
		others: map.rest + others.map(([, c]) => c!.d).join(''),
		country: country.d,
		box: boxAround(country.d)
	};
}

/** Where the number of each region goes on the map: well inside its largest land. */
const NUMBER_AT: Record<keyof typeof map.views, [number, number]> = {
	africa: [4650, 1950],
	asia: [6300, 1200],
	europe: [4560, 850],
	'north-america': [1850, 1100],
	'south-america': [2750, 2500],
	oceania: [7750, 2900]
};

/** Each region of the world as one shape, with a place for its number near the middle. */
export function worldRegions() {
	const regions = Object.keys(map.views) as (keyof typeof map.views)[];
	return {
		view: map.world as Box,
		rest: map.rest,
		regions: regions.map((region) => {
			const inside = Object.values(map.countries).filter((c) => c.region === region);
			return { region, d: inside.map((c) => c.d).join(''), at: NUMBER_AT[region] };
		})
	};
}
