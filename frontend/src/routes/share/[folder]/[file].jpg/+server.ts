import { error, redirect } from '@sveltejs/kit';
import { m } from '#lib/paraglide/messages.js';
import { api } from '#lib/server/api.ts';
import { sharePicture } from '#lib/server/share.ts';
import { PHOTOS } from '#lib/site.ts';
import type { Photo } from '#lib/types.ts';

/** The picture for a shared link: one of our photos with its credit. `?library` marks a news
 *  story's, which is never of the event itself. */
export const GET = async ({ fetch, params, url }) => {
	const { folder, file } = params;
	const photo = await api<Pick<Photo, 'focus' | 'credit' | 'license'>>(
		fetch,
		`photos/${encodeURIComponent(folder)}/${encodeURIComponent(file)}/credit/`
	);
	const files = await Promise.all([
		fetch(`${PHOTOS}/${folder}/${file}-1600.webp`),
		fetch('/logo/logo-one-line-on-light.png')
	]);
	if (files.some((f) => !f.ok)) error(404);
	const [image, logo] = await Promise.all(
		files.map(async (f) => Buffer.from(await f.arrayBuffer()))
	);
	const label = url.searchParams.has('library') ? m.news_photo_by() : m.photo_by();
	const picture = await sharePicture(image, logo, {
		focus: photo.focus,
		words: `${label} ${photo.credit}, ${photo.license}`
	});
	if (!picture) redirect(302, '/share.png');
	return new Response(new Uint8Array(picture), {
		headers: { 'Content-Type': 'image/jpeg', 'Cache-Control': 'public, max-age=604800' }
	});
};
