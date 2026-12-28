import { json } from '@sveltejs/kit';
import { photoPage } from '#lib/server/photos.ts';

/** The next photos, for the wall as it grows. The browser can't reach the API itself. */
export const GET = async ({ fetch, url }) => json((await photoPage(fetch, url)).photos);
