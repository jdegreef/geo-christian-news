import { redirect } from '@sveltejs/kit';
import type { Handle } from '@sveltejs/kit/hooks';
import { SHOWN_LANGUAGES } from '#lib/languages.ts';
import { SITE_HOST } from '#lib/site.ts';
import { deLocalizeUrl, getTextDirection } from '#lib/paraglide/runtime.js';
import { paraglideMiddleware } from '#lib/paraglide/server.js';

export const handle: Handle = ({ event, resolve }) =>
	paraglideMiddleware(event.request, async ({ locale }) => {
		// Not a permanent move: the page is there once its language is shown.
		if (!SHOWN_LANGUAGES.includes(locale)) {
			const { pathname, search } = deLocalizeUrl(event.url);
			// One slash at the start: two would lead to another site.
			redirect(302, pathname.replace(/^\/+/, '/') + search);
		}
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
