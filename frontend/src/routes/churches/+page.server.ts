import { utcDay } from '#lib/dates.svelte.ts';
import { api } from '#lib/server/api.ts';
import type { CountryCard, CountryMoments, Photo } from '#lib/types.ts';

export const load = async ({ fetch }) => {
	const [countries, moments, photos] = await Promise.all([
		api<CountryCard[]>(fetch, 'countries/'),
		api<CountryMoments[]>(fetch, 'moments/'),
		api<Photo[]>(fetch, 'home-photos/')
	]);
	return {
		countries: countries.map(({ slug, name }) => ({ slug, name })),
		moments,
		photo: photos.find((p) => p.file === 'romania-baptist-choir') ?? photos[0],
		day: utcDay()
	};
};
