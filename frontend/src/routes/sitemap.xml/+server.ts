import { api } from '#lib/server/api.ts';
import { COLLECTIONS } from '#lib/collections.ts';
import { localizeHref, type Locale } from '#lib/paraglide/runtime.js';
import { LISTED_LANGUAGES, SITE_URL } from '#lib/site.ts';
import type {
	ArticleCard,
	ChildrensCard,
	CountryCard,
	GuideCard,
	Infographics,
	PageCard,
	RegionCard,
	TopicCard
} from '#lib/types.ts';

/** The finished pages of one language. Unfinished ones carry a noindex tag. */
async function pathsIn(language: Locale, fetch: typeof globalThis.fetch): Promise<string[]> {
	const [countries, children, guides, articles, worship, essays, regions, topics, drawn] =
		await Promise.all([
			api<CountryCard[]>(fetch, 'countries/', { language }),
			api<ChildrensCard[]>(fetch, 'children/', { language }),
			api<GuideCard[]>(fetch, 'guides/', { language }),
			api<ArticleCard[]>(fetch, 'articles/', { language }),
			api<PageCard[]>(fetch, 'worship/', { language }),
			api<PageCard[]>(fetch, 'photo-essays/', { language }),
			api<RegionCard[]>(fetch, 'regions/', { language }),
			api<TopicCard[]>(fetch, 'topics/', { language }),
			api<Infographics>(fetch, 'infographics/', { language })
		]);
	const finished = children.filter((c) => c.finished);
	const read = guides.filter((g) => g.finished);
	const checked = articles.filter((a) => a.finished);
	const worshipped = worship.filter((w) => w.finished);
	const told = essays.filter((e) => e.finished);
	return [
		'/',
		'/about',
		...countries
			.filter((c) => c.finished)
			.flatMap((c) => [
				`/countries/${c.slug}`,
				...(c.has_history_page ? [`/countries/${c.slug}/history`] : [])
			]),
		...(finished.length ? ['/children'] : []),
		...finished.map((c) => `/countries/${c.slug}/children`),
		...(read.length ? ['/guides'] : []),
		...read.map((g) => `/guides/${g.key}`),
		...(checked.length ? ['/articles'] : []),
		...COLLECTIONS.filter((c) => checked.some((a) => a.kind === c.kind)).map((c) => c.path),
		...checked.map((a) => `/articles/${a.key}`),
		...(worshipped.length ? ['/worship'] : []),
		...worshipped.map((w) => `/worship/${w.key}`),
		...(told.length ? ['/photo-essays'] : []),
		...told.map((e) => `/photo-essays/${e.key}`),
		...drawn.explainers.filter((e) => e.finished).map((e) => `/infographics/${e.key}`),
		...regions.filter((r) => r.finished).map((r) => `/regions/${r.slug}`),
		...(topics.some((t) => t.finished) ? ['/topics'] : []),
		...topics.filter((t) => t.finished).map((t) => `/topics/${t.slug}`)
	].map((path) => localizeHref(path, { locale: language }));
}

/** One sitemap for every language that search engines may list. */
export const GET = async ({ fetch }) => {
	const paths = (await Promise.all(LISTED_LANGUAGES.map((l) => pathsIn(l, fetch)))).flat();
	const urls = paths.map((path) => `<url><loc>${SITE_URL}${path}</loc></url>`).join('');
	return new Response(
		`<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">${urls}</urlset>`,
		{ headers: { 'Content-Type': 'application/xml' } }
	);
};
