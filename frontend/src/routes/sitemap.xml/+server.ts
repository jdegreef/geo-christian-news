import { api } from '#lib/server/api.ts';
import { SITE_HOST } from '#lib/site.ts';
import type { CountryCard } from '#lib/types.ts';

/** Lists finished country pages only. Unfinished ones also carry a noindex tag. */
export const GET = async ({ fetch }) => {
	const countries = await api<CountryCard[]>(fetch, 'countries/');
	const paths = [
		'/',
		'/about',
		...countries
			.filter((c) => c.finished)
			.flatMap((c) => [
				`/countries/${c.slug}`,
				...(c.has_history_page ? [`/countries/${c.slug}/history`] : [])
			])
	];
	const urls = paths.map((path) => `<url><loc>https://${SITE_HOST}${path}</loc></url>`).join('');
	return new Response(
		`<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">${urls}</urlset>`,
		{ headers: { 'Content-Type': 'application/xml' } }
	);
};
