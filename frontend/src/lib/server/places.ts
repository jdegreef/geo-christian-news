import { api } from '#lib/server/api.ts';
import { getLocale } from '#lib/paraglide/runtime.js';
import { placeName, type Browse, type Named, type RegionCard } from '#lib/types.ts';

/** Every country in the world by its part of the world, for a reader to choose from. */
export async function countriesByRegion(fetch: typeof globalThis.fetch) {
	const [{ places }, regions] = await Promise.all([
		api<Browse>(fetch, 'places/'),
		api<RegionCard[]>(fetch, 'regions/')
	]);
	const locale = getLocale();
	return regions.map(({ slug, name }) => ({
		slug,
		name,
		countries: places
			.filter((place) => place.region === slug)
			.map((place): Named => ({ slug: place.slug, name: placeName(place, locale) ?? place.iso2 }))
			.sort((a, b) => a.name.localeCompare(b.name, locale))
	}));
}
export type Regions = Awaited<ReturnType<typeof countriesByRegion>>;

/** The countries an address names, as `?c=kenya&c=ghana`, each once and in the lists' order. */
export function chosenFrom(url: URL, regions: Regions): Named[] {
	const asked = new Set(url.searchParams.getAll('c'));
	return regions.flatMap((region) => region.countries.filter(({ slug }) => asked.has(slug)));
}
