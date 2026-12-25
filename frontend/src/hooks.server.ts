import type { Handle } from '@sveltejs/kit/hooks';
import { SITE_HOST } from '#lib/site.ts';
import { getTextDirection } from '#lib/paraglide/runtime.js';
import { paraglideMiddleware } from '#lib/paraglide/server.js';

export const handle: Handle = ({ event, resolve }) =>
	paraglideMiddleware(event.request, async ({ locale }) => {
		const response = await resolve(event, {
			transformPageChunk: ({ html }) =>
				html.replace('%lang%', locale).replace('%dir%', getTextDirection(locale))
		});
		// The same site also answers at its Render address. Only the real one belongs in search.
		if (event.url.host !== SITE_HOST) response.headers.set('X-Robots-Tag', 'noindex');
		return response;
	});
