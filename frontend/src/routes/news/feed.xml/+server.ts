import { m } from '#lib/paraglide/messages.js';
import { getLocale, localizeHref } from '#lib/paraglide/runtime.js';
import { api } from '#lib/server/api.ts';
import { chosenFrom, countriesByRegion } from '#lib/server/places.ts';
import { SITE_URL } from '#lib/site.ts';
import type { Story } from '#lib/types.ts';

const MOST = 50;
const escape = (text: string) =>
	text.replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]!);

/** Published news for a news reader app: all of it, or `?c=kenya&c=ghana` for some countries. */
export const GET = async ({ fetch, url }) => {
	const [stories, regions] = await Promise.all([
		api<Story[]>(fetch, 'news/'),
		countriesByRegion(fetch)
	]);
	const chosen = chosenFrom(url, regions);
	const slugs = new Set(chosen.map(({ slug }) => slug));
	// A country we don't know has no news. It must not become everybody's.
	const all = !url.searchParams.has('c');
	const items = stories
		.filter((story) => all || story.countries.some(({ slug }) => slugs.has(slug)))
		.slice(0, MOST)
		.map((story) => {
			const address = escape(SITE_URL + localizeHref(`/news/${story.key}`));
			return (
				`<item><title>${escape(story.headline)}</title><link>${address}</link>` +
				`<guid>${address}</guid><pubDate>${new Date(story.date).toUTCString()}</pubDate>` +
				`<description>${escape(story.summary)}</description></item>`
			);
		});
	const title = all
		? m.feed_title_all()
		: m.feed_title({ names: chosen.map(({ name }) => name).join(', ') });
	return new Response(
		'<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel>' +
			`<title>${escape(title)}</title><link>${SITE_URL}${localizeHref('/news')}</link>` +
			`<description>${escape(m.news_intro())}</description><language>${getLocale()}</language>` +
			`${items.join('')}</channel></rss>`,
		{
			headers: {
				'Content-Type': 'application/rss+xml; charset=utf-8',
				'Cache-Control': 'public, max-age=900',
				'X-Robots-Tag': 'noindex'
			}
		}
	);
};
