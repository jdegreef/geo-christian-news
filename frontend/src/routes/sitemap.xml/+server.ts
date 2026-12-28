import { api } from '#lib/server/api.ts';
import { SITE_URL } from '#lib/site.ts';
import type {
	ArticleCard,
	ChildrensCard,
	CountryCard,
	GuideCard,
	PageCard,
	RegionCard,
	TopicCard
} from '#lib/types.ts';

/** Lists finished pages only. Unfinished ones also carry a noindex tag. */
export const GET = async ({ fetch }) => {
	const [countries, children, guides, articles, worship, regions, topics] = await Promise.all([
		api<CountryCard[]>(fetch, 'countries/'),
		api<ChildrensCard[]>(fetch, 'children/'),
		api<GuideCard[]>(fetch, 'guides/'),
		api<ArticleCard[]>(fetch, 'articles/'),
		api<PageCard[]>(fetch, 'worship/'),
		api<RegionCard[]>(fetch, 'regions/'),
		api<TopicCard[]>(fetch, 'topics/')
	]);
	const finished = children.filter((c) => c.finished);
	const read = guides.filter((g) => g.finished);
	const checked = articles.filter((a) => a.finished);
	const worshipped = worship.filter((w) => w.finished);
	const paths = [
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
		...checked.map((a) => `/articles/${a.key}`),
		...(worshipped.length ? ['/worship'] : []),
		...worshipped.map((w) => `/worship/${w.key}`),
		...regions.filter((r) => r.finished).map((r) => `/regions/${r.slug}`),
		...(topics.some((t) => t.finished) ? ['/topics'] : []),
		...topics.filter((t) => t.finished).map((t) => `/topics/${t.slug}`)
	];
	const urls = paths.map((path) => `<url><loc>${SITE_URL}${path}</loc></url>`).join('');
	return new Response(
		`<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">${urls}</urlset>`,
		{ headers: { 'Content-Type': 'application/xml' } }
	);
};
