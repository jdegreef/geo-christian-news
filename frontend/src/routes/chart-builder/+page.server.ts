import { chartFrom } from '#lib/server/chart.ts';
import { countriesByRegion } from '#lib/server/places.ts';

export const load = async ({ fetch, url }) => {
	const [made, regions] = await Promise.all([chartFrom(fetch, url), countriesByRegion(fetch)]);
	return { ...made, regions };
};
