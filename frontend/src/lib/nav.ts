import { m } from '#lib/paraglide/messages.js';
import { COLLECTIONS } from '#lib/collections.ts';
import type { IconName } from '#lib/Icon.svelte';

/** A page, by the name a link to it has. */
interface Link {
	path: string;
	label: () => string;
}
/** A page, with a line about it for a card. */
export interface Card extends Link {
	intro: () => string;
}

/** The menu bar, in order. `holds`: sections elsewhere that belong to this one. */
export const SECTIONS: (Link & { icon: IconName; hue: string; holds?: string[] })[] = [
	{
		path: '/countries',
		label: m.nav_countries,
		icon: 'globe',
		hue: 'indigo',
		holds: ['/regions', '/spread']
	},
	{
		path: '/news',
		label: m.nav_news,
		icon: 'news',
		hue: 'ochre',
		holds: ['/on-this-day', '/church-calendar']
	},
	{ path: '/topics', label: m.nav_topics, icon: 'tiles', hue: 'plum' },
	{
		path: '/data',
		label: m.nav_numbers,
		icon: 'bars',
		hue: 'cypress',
		holds: [
			'/compare',
			'/rankings',
			'/needs',
			'/facts',
			'/hundred',
			'/then-and-now',
			'/bible-translation',
			'/freedom',
			'/missionaries',
			'/charts',
			'/chart-builder',
			'/downloads'
		]
	},
	{ path: '/persecution', label: m.persecution, icon: 'candle', hue: 'ochre' },
	{
		path: '/pray',
		label: m.nav_pray,
		icon: 'heart',
		hue: 'oxblood',
		holds: ['/churches', '/mission-moment']
	},
	{
		path: '/learn',
		label: m.nav_learn,
		icon: 'book',
		hue: 'indigo',
		holds: [
			'/guides',
			'/articles',
			'/worship',
			'/family-tree',
			'/children',
			'/glossary',
			'/infographics',
			...COLLECTIONS.map(({ path }) => path)
		]
	},
	{
		path: '/photos',
		label: m.nav_photos,
		icon: 'photo',
		hue: 'slate',
		holds: ['/photo-essays']
	}
];

/** More ways to see the numbers. The footer and the Compare page link to them. */
export const MORE: Card[] = [
	{ path: '/data', label: m.data_title, intro: m.data_intro },
	{ path: '/rankings', label: m.rank_title, intro: m.rank_intro },
	{ path: '/needs', label: m.needs_title, intro: m.needs_intro },
	{ path: '/facts', label: m.facts_title, intro: m.facts_page_intro },
	{ path: '/facts/library', label: m.library_title, intro: m.library_intro },
	{ path: '/chart-builder', label: m.builder_title, intro: m.builder_note }
];

/** What there is to read. The footer and the Learn page link to it. */
export const READ: Card[] = [
	{ path: '/guides', label: m.guides_title, intro: m.guides_intro },
	{ path: '/articles', label: m.articles, intro: m.articles_intro },
	{ path: '/worship', label: m.worship_title, intro: m.worship_intro },
	{ path: '/photo-essays', label: m.essays_title, intro: m.essays_intro },
	{ path: '/infographics', label: m.info_title, intro: m.info_intro },
	{ path: '/family-tree', label: m.tree_title, intro: m.tree_intro },
	{ path: '/glossary', label: m.glossary_title, intro: m.glossary_intro },
	...COLLECTIONS.map(({ path, title, intro }) => ({ path, label: title, intro }))
];

/** The pages that grow out of the news. Each links to the others. */
export const NEWS: Card[] = [
	{ path: '/news/week', label: m.week_title, intro: m.week_intro },
	{ path: '/news/behind', label: m.behind_title, intro: m.behind_intro },
	{ path: '/news/timelines', label: m.timelines_title, intro: m.timelines_intro },
	{ path: '/news/good', label: m.good_title, intro: m.good_intro },
	{ path: '/on-this-day', label: m.day_title, intro: m.day_intro },
	{ path: '/church-calendar', label: m.year_title, intro: m.year_intro }
];

/** The footer: every section, in four lists. */
export const FOOTER: { title: () => string; links: Link[] }[] = [
	{
		title: m.footer_countries,
		links: [
			{ path: '/countries', label: m.nav_countries },
			{ path: '/topics', label: m.nav_topics },
			{ path: '/compare', label: m.nav_compare },
			...MORE,
			{ path: '/photos', label: m.nav_photos }
		]
	},
	{
		title: m.footer_news,
		links: [{ path: '/news', label: m.nav_news }, ...NEWS]
	},
	{
		title: m.footer_learn,
		links: [
			{ path: '/pray', label: m.nav_pray },
			{ path: '/persecution', label: m.persecution_title },
			{ path: '/churches', label: m.churches_title },
			{ path: '/mission-moment', label: m.moment },
			{ path: '/learn', label: m.learn_title },
			...READ,
			{ path: '/children', label: m.children_title }
		]
	},
	{
		title: m.nav_about,
		links: [
			{ path: '/about', label: m.about_title },
			{ path: '/news/how-we-check', label: m.check_link },
			{ path: '/ask', label: m.ask_title },
			{ path: '/follow', label: m.follow_title },
			{ path: '/church-map', label: m.churchmap_title }
		]
	}
];
