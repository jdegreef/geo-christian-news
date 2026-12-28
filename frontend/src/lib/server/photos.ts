import { api } from '#lib/server/api.ts';
import { getLocale } from '#lib/paraglide/runtime.js';
import { placeName, type PhotoPage, type Place, type WallPhoto } from '#lib/types.ts';

/** As the API gives them: a country with no page of its own has only its code for a name. */
type Unnamed<T> = Omit<T, 'country'> & { country: Place | null };
type RawPage = Omit<PhotoPage, 'lead' | 'photos' | 'albums' | 'regions'> & {
	lead: Unnamed<WallPhoto> | null;
	photos: Unnamed<WallPhoto>[];
	albums: (Omit<PhotoPage['albums'][number], 'cover'> & { cover: Unnamed<WallPhoto> | null })[];
	regions: (Omit<PhotoPage['regions'][number], 'countries'> & {
		countries: (Place & { count: number })[];
	})[];
};

const name = (place: Place) => placeName(place, getLocale()) ?? place.iso2;
const named = ({ country, ...photo }: Unnamed<WallPhoto>): WallPhoto => ({
	...photo,
	country: country && { slug: country.slug, name: name(country), has_page: !!country.name }
});

/** One page of the photos, for the album, place and page number in an address. */
export async function photoPage(fetch: typeof globalThis.fetch, url: URL): Promise<PhotoPage> {
	const params = Object.fromEntries(
		['album', 'place', 'page'].map((key) => [key, url.searchParams.get(key) ?? ''])
	);
	const raw = await api<RawPage>(fetch, 'photos/', params);
	return {
		...raw,
		lead: raw.lead && named(raw.lead),
		photos: raw.photos.map(named),
		albums: raw.albums.map((album) => ({ ...album, cover: album.cover && named(album.cover) })),
		regions: raw.regions.map((region) => ({
			...region,
			countries: region.countries
				.map((place) => ({ slug: place.slug, name: name(place), count: place.count }))
				.sort((a, b) => a.name.localeCompare(b.name, getLocale()))
		}))
	};
}

/** One photo, and more from the same country. */
export async function onePhoto(fetch: typeof globalThis.fetch, folder: string, file: string) {
	const raw = await api<{ photo: Unnamed<WallPhoto>; more: Unnamed<WallPhoto>[] }>(
		fetch,
		`photos/${encodeURIComponent(folder)}/${encodeURIComponent(file)}/`
	);
	return { photo: named(raw.photo), more: raw.more.map(named) };
}
