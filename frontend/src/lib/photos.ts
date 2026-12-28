import { localizeHref } from '#lib/paraglide/runtime.js';
import { PHOTOS } from '#lib/site.ts';
import type { WallPhoto } from '#lib/types.ts';

/** The photo's own page. */
export const photoHref = (photo: WallPhoto) =>
	localizeHref(`/photos/${photo.folder}/${photo.file}`);

/** The photos page with an album or a place chosen. */
export function wallHref(choice: { album?: string; place?: string; page?: number }) {
	const chosen = Object.entries(choice).filter(([, value]) => value);
	const query = new URLSearchParams(chosen.map(([key, value]) => [key, String(value)]));
	return localizeHref(chosen.length ? `/photos?${query}` : '/photos');
}

export const src = (photo: WallPhoto, width: 800 | 1600) =>
	`${PHOTOS}/${photo.folder}/${photo.file}-${width}.webp`;
export const srcset = (photo: WallPhoto) => `${src(photo, 800)} 800w, ${src(photo, 1600)} 1600w`;
