import { m } from '#lib/paraglide/messages.js';
import type { ArticleCard } from '#lib/types.ts';

/** Kinds of article that also have a page of their own, where each is shown with a photo. */
export const COLLECTIONS: {
	kind: ArticleCard['kind'];
	path: string;
	title: () => string;
	intro: () => string;
	/** The link back from one article to the whole collection. */
	all: () => string;
	note?: () => string;
}[] = [
	{
		kind: 'city',
		path: '/cities',
		title: m.cities,
		intro: m.cities_intro,
		all: m.articles_all_cities
	},
	{
		kind: 'building',
		path: '/great-churches',
		title: m.buildings,
		intro: m.buildings_intro,
		all: m.articles_all_buildings
	},
	{
		kind: 'sunday',
		path: '/sundays',
		title: m.sundays,
		intro: m.sundays_intro,
		all: m.articles_all_sundays,
		note: m.sundays_note
	}
];
