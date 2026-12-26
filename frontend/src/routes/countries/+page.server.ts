import { api } from '#lib/server/api.ts';
import { getLocale } from '#lib/paraglide/runtime.js';
import { read } from '#lib/needs.ts';
import { placeName, type Browse, type CountryCard, type RegionCard } from '#lib/types.ts';

const WAYS = ['region', 'tradition', 'size', 'need'] as const;

/** From how many Christians on a country is in each group, largest first. */
const SIZES = [100e6, 50e6, 10e6, 1e6, 0];

/** The groups a reader can browse by, in order, and which one a country is in. */
const groupings: Record<
	Exclude<(typeof WAYS)[number], 'region'>,
	{ keys: string[]; of: (place: Browse['places'][number]) => string }
> = {
	tradition: {
		keys: ['catholic', 'protestant', 'orthodox', 'unknown'],
		of: (place) => place.tradition ?? 'unknown'
	},
	size: {
		keys: [...SIZES.map((_, i) => String(i)), 'unknown'],
		of: ({ christians }) =>
			christians === null ? 'unknown' : String(SIZES.findIndex((from) => christians >= from))
	},
	need: {
		keys: ['3', '2', '1', '0', 'unknown'],
		of: ({ figures }) => String(read('together', figures, undefined)?.value ?? 'unknown')
	}
};

export const load = async ({ fetch, url }) => {
	const by = WAYS.find((way) => way === url.searchParams.get('by'));
	const countries = await api<CountryCard[]>(fetch, 'countries/');
	if (!by) return { by, countries, groups: [], sources: [] };

	const [{ places, sources }, regions] = await Promise.all([
		api<Browse>(fetch, 'places/'),
		api<RegionCard[]>(fetch, 'regions/')
	]);
	const locale = getLocale();
	const named = places
		.map((place) => ({ ...place, name: placeName(place, locale) ?? place.iso2 }))
		.sort((a, b) => a.name.localeCompare(b.name, locale));
	const keys = by === 'region' ? regions.map((r) => r.slug) : groupings[by].keys;
	const of = by === 'region' ? (p: (typeof named)[number]) => p.region : groupings[by].of;
	const used = {
		region: [],
		tradition: ['tradition'],
		size: ['christians'],
		need: ['poverty', 'literacy', 'internet_share']
	}[by];
	return {
		by,
		countries,
		groups: keys
			.map((key) => ({
				key,
				name: regions.find((r) => r.slug === key)?.name,
				// The groups alone, without the figures: Pew's terms allow excerpts, not whole tables.
				places: named
					.filter((place) => of(place) === key)
					.map(({ slug, name, has_page, day }) => ({ slug, name, has_page, day }))
			}))
			.filter((group) => group.places.length),
		sources: used.map((key) => sources[key])
	};
};
