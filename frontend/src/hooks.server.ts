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
		// The charts under /embed are made to be shown inside other people's sites.
		const policy = response.headers.get('content-security-policy');
		if (policy && event.route.id?.startsWith('/embed/'))
			response.headers.set(
				'content-security-policy',
				policy.replace("frame-ancestors 'none'", 'frame-ancestors *')
			);
		return response;
	});
