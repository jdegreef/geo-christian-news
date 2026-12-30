import { api } from '#lib/server/api.ts';
import { photoPage } from '#lib/server/photos.ts';
import type { PageCard } from '#lib/types.ts';

export const load = async ({ fetch, url }) => {
	const [gallery, essays] = await Promise.all([
		photoPage(fetch, url),
		api<PageCard[]>(fetch, 'photo-essays/')
	]);
	return {
		gallery,
		essays,
		album: url.searchParams.get('album') ?? '',
		place: url.searchParams.get('place') ?? ''
	};
};
