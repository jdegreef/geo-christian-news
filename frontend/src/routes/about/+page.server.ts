import { api } from '#lib/server/api.ts';
import type { Photo } from '#lib/types.ts';

export const load = async ({ fetch }) => {
	const photos = await api<Photo[]>(fetch, 'home-photos/');
	return { photo: photos.find((p) => p.file === 'germany-pentecost') ?? photos[0] };
};
