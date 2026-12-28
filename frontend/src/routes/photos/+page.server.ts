import { photoPage } from '#lib/server/photos.ts';

export const load = async ({ fetch, url }) => ({
	gallery: await photoPage(fetch, url),
	album: url.searchParams.get('album') ?? '',
	place: url.searchParams.get('place') ?? ''
});
