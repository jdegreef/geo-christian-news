import map from '#lib/map.json';

const { middle, scale, left, top } = map.projection;
const radians = (degrees: number) => (degrees * Math.PI) / 180;

const [a1, a2, a3, a4] = [1.340264, -0.081106, 0.000893, 0.003796];

/** Where a place lies on map.json: the Equal Earth projection, as in scripts/build_map.py. */
export function project(latitude: number, longitude: number): { x: number; y: number } {
	const lon = ((((longitude - middle + 180) % 360) + 360) % 360) - 180;
	const t = Math.asin((Math.sqrt(3) / 2) * Math.sin(radians(latitude)));
	const slope = 9 * a4 * t ** 8 + 7 * a3 * t ** 6 + 3 * a2 * t ** 2 + a1;
	const x = (2 * Math.sqrt(3) * radians(lon) * Math.cos(t)) / (3 * slope);
	const y = -(a4 * t ** 9 + a3 * t ** 7 + a2 * t ** 3 + a1 * t);
	return { x: x * scale - left, y: y * scale - top };
}

/** The other way: the latitude and longitude, in degrees, of a point on map.json. */
export function unproject(x: number, y: number): { latitude: number; longitude: number } {
	const up = -(y + top) / scale;
	// Newton's method. Three rounds would do; the curve is nearly straight.
	let t = up / a1;
	for (let i = 0; i < 6; i++) {
		const height = a4 * t ** 9 + a3 * t ** 7 + a2 * t ** 3 + a1 * t - up;
		t -= height / (9 * a4 * t ** 8 + 7 * a3 * t ** 6 + 3 * a2 * t ** 2 + a1);
	}
	const slope = 9 * a4 * t ** 8 + 7 * a3 * t ** 6 + 3 * a2 * t ** 2 + a1;
	const lon = ((x + left) / scale) * ((3 * slope) / (2 * Math.sqrt(3) * Math.cos(t)));
	return {
		latitude: (Math.asin((2 / Math.sqrt(3)) * Math.sin(t)) * 180) / Math.PI,
		longitude: (((((lon * 180) / Math.PI + middle + 180) % 360) + 360) % 360) - 180
	};
}
